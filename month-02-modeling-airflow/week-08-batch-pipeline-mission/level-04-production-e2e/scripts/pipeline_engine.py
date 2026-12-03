"""
Month 2 Production Batch Pipeline - Core Engine

각 단계(스테이징 검증 → SCD2 차원 적재 → Fact 증분 적재 → 데이터 품질 게이트 →
볼륨 이상치 → 감사 로그)를 개별 메서드로 노출하여 Airflow DAG 의 각 태스크가
호출할 수 있도록 모듈화했습니다.

데이터 웨어하우스 백엔드:
  - 기본: sqlite (standalone 실행 및 로컬 테스트용)
  - 프로덕션 E2E: 환경변수 MONTH2_PG_DSN 지정 시 실제 PostgreSQL 사용
        export MONTH2_PG_DSN="host=localhost port=5435 dbname=analytics_dw user=de_user password=de_password123"

품질 게이트는 실패 시 AirflowException 을 발생시켜 태스크를 실제로 FAILED 처리합니다.
"""
import json
import os
import sqlite3
from datetime import datetime

try:
    from airflow.exceptions import AirflowException
except ImportError:  # Airflow 밖(standalone)에서 실행될 때
    class AirflowException(Exception):
        pass


class Month2BatchPipeline:
    def __init__(self, sqlite_path: str = "production_dw.db", pg_dsn: str | None = None):
        self.pg_dsn = pg_dsn or os.environ.get("MONTH2_PG_DSN")
        self.sqlite_path = sqlite_path
        self.is_pg = bool(self.pg_dsn)
        self.ph = "%s" if self.is_pg else "?"

    # ---------------------------------------------------------------- connection
    def connect(self):
        if self.is_pg:
            import psycopg2
            return psycopg2.connect(self.pg_dsn)
        return sqlite3.connect(self.sqlite_path)

    def _serial_pk(self) -> str:
        return "SERIAL PRIMARY KEY" if self.is_pg else "INTEGER PRIMARY KEY AUTOINCREMENT"

    # ---------------------------------------------------------------- schema
    def init_schema(self, conn):
        cur = conn.cursor()
        cur.execute(f"""
            CREATE TABLE IF NOT EXISTS dim_user_scd2 (
                user_sk {self._serial_pk()},
                user_id TEXT NOT NULL,
                tier TEXT NOT NULL,
                city TEXT NOT NULL,
                effective_from TEXT NOT NULL,
                effective_to TEXT NOT NULL,
                is_current INTEGER NOT NULL
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS fact_daily_sales (
                order_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                amount INTEGER NOT NULL,
                batch_date TEXT NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS pipeline_audit_log (
                run_id TEXT PRIMARY KEY,
                batch_date TEXT NOT NULL,
                status TEXT NOT NULL,
                total_records INTEGER NOT NULL,
                duration_ms INTEGER NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()

    # ---------------------------------------------------------------- Stage 1: staging + validation
    def stage_and_validate(self, batch_date: str, staging_dir: str | None = None) -> list:
        """원천 이벤트를 읽어 스키마 검증(필수필드/음수금액) 후 유효 레코드만 반환."""
        records = self._read_or_generate_staging(batch_date, staging_dir)
        valid, invalid = [], 0
        for r in records:
            if not r.get("event_id") or not r.get("user_id"):
                invalid += 1
                continue
            if float(r.get("amount", 0)) < 0:
                invalid += 1
                continue
            valid.append(r)
        print(f"🧹 [Stage/Validate] 원천 {len(records)}건 → 유효 {len(valid)}건 / 격리 {invalid}건")
        if not valid:
            raise AirflowException("검증 후 유효 레코드가 0건입니다. 원천 수집을 확인하세요.")
        return valid

    def _read_or_generate_staging(self, batch_date: str, staging_dir: str | None) -> list:
        if staging_dir:
            path = os.path.join(staging_dir, f"raw_events_{batch_date.replace('-', '')}.jsonl")
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    return [json.loads(line) for line in f if line.strip()]
        # 스테이징 파일이 없으면 데모용 샘플 생성 (음수 금액 이상치 1건 포함)
        return [
            {"event_id": "EVT-1001", "user_id": "U1", "event_type": "PURCHASE", "amount": 150000, "timestamp": f"{batch_date}T10:15:00"},
            {"event_id": "EVT-1002", "user_id": "U2", "event_type": "PURCHASE", "amount": 85000, "timestamp": f"{batch_date}T10:18:20"},
            {"event_id": "EVT-1003", "user_id": "U1", "event_type": "VIEW", "amount": 0, "timestamp": f"{batch_date}T11:40:00"},
            {"event_id": "EVT-1004", "user_id": "U3", "event_type": "PURCHASE", "amount": -5000, "timestamp": f"{batch_date}T12:00:00"},
        ]

    # ---------------------------------------------------------------- Stage 2a: SCD2 dim
    def load_dim_scd2(self, conn, batch_date: str, updates: list | None = None):
        cur = conn.cursor()
        ph = self.ph
        updates = updates or [
            {"user_id": "U1", "tier": "VIP", "city": "Seoul"},
            {"user_id": "U2", "tier": "GOLD", "city": "Busan"},
            {"user_id": "U3", "tier": "SILVER", "city": "Incheon"},
        ]
        for u in updates:
            cur.execute(
                f"SELECT user_sk, tier, city FROM dim_user_scd2 WHERE user_id = {ph} AND is_current = 1",
                (u["user_id"],),
            )
            row = cur.fetchone()
            if row:
                old_sk, old_tier, old_city = row
                if old_tier != u["tier"] or old_city != u["city"]:
                    cur.execute(
                        f"UPDATE dim_user_scd2 SET effective_to = {ph}, is_current = 0 WHERE user_sk = {ph}",
                        (batch_date, old_sk),
                    )
                    self._insert_dim(cur, u, batch_date)
                    print(f"  🔄 [SCD2] {u['user_id']} 변경 이력 신규 버전 발급")
            else:
                self._insert_dim(cur, u, batch_date)
                print(f"  ✨ [SCD2] {u['user_id']} 신규 차원 등록")
        conn.commit()

    def _insert_dim(self, cur, u, batch_date):
        ph = self.ph
        cur.execute(
            f"""INSERT INTO dim_user_scd2 (user_id, tier, city, effective_from, effective_to, is_current)
                VALUES ({ph}, {ph}, {ph}, {ph}, '9999-12-31', 1)""",
            (u["user_id"], u["tier"], u["city"], batch_date),
        )

    # ---------------------------------------------------------------- Stage 2b: fact incremental
    def load_fact_incremental(self, conn, batch_date: str, records: list) -> int:
        cur = conn.cursor()
        ph = self.ph
        loaded = 0
        for r in records:
            if r.get("event_type") != "PURCHASE":
                continue
            order_id = r["event_id"].replace("EVT", "ORD")
            cur.execute(
                f"""INSERT INTO fact_daily_sales (order_id, user_id, amount, batch_date, updated_at)
                    VALUES ({ph}, {ph}, {ph}, {ph}, CURRENT_TIMESTAMP)
                    ON CONFLICT(order_id) DO UPDATE SET
                        amount = excluded.amount, batch_date = excluded.batch_date,
                        updated_at = CURRENT_TIMESTAMP""",
                (order_id, r["user_id"], int(r["amount"]), batch_date),
            )
            loaded += 1
        conn.commit()
        print(f"💾 [Fact] {loaded}건 멱등 UPSERT 적재 (batch_date={batch_date})")
        return loaded

    # ---------------------------------------------------------------- Stage 3a: quality gate
    def run_quality_gate(self, conn):
        cur = conn.cursor()
        # 1) 음수/0 금액 검사
        cur.execute("SELECT COUNT(*) FROM fact_daily_sales WHERE amount <= 0")
        bad = cur.fetchone()[0]
        if bad:
            raise AirflowException(f"품질 실패: 비정상 금액(<=0) {bad}건 발견")
        # 2) 참조 무결성: fact.user_id 가 dim 에 존재하는지
        cur.execute("""
            SELECT COUNT(*) FROM fact_daily_sales f
            LEFT JOIN dim_user_scd2 d ON f.user_id = d.user_id AND d.is_current = 1
            WHERE d.user_id IS NULL
        """)
        orphans = cur.fetchone()[0]
        if orphans:
            raise AirflowException(f"품질 실패: 차원에 없는 고아 팩트 {orphans}건")
        print("🛡️ [Quality Gate] 금액 범위 + 참조 무결성 검증 통과")

    # ---------------------------------------------------------------- Stage 3b: volume anomaly
    def check_volume_anomaly(self, conn, batch_date: str, threshold_pct: float = 0.5):
        cur = conn.cursor()
        ph = self.ph
        cur.execute(f"SELECT COUNT(*) FROM fact_daily_sales WHERE batch_date = {ph}", (batch_date,))
        today = cur.fetchone()[0]
        cur.execute(f"SELECT COUNT(*) FROM fact_daily_sales WHERE batch_date <> {ph}", (batch_date,))
        hist = cur.fetchone()[0] or today  # 과거 데이터 없으면 today 기준
        avg = max(hist, 1)
        if today < avg * (1 - threshold_pct):
            print(f"⚠️ [Volume] 급감 경고: 금일 {today}건 (과거 {avg}건)")
        else:
            print(f"📊 [Volume] 정상 범위: 금일 {today}건")
        return today

    # ---------------------------------------------------------------- Stage 4: audit
    def write_audit_log(self, conn, batch_date: str, total_records: int, duration_ms: int) -> str:
        cur = conn.cursor()
        ph = self.ph
        run_id = f"RUN-{batch_date.replace('-', '')}-{int(datetime.now().timestamp())}"
        cur.execute(
            f"INSERT INTO pipeline_audit_log (run_id, batch_date, status, total_records, duration_ms) "
            f"VALUES ({ph}, {ph}, 'SUCCESS', {ph}, {ph})",
            (run_id, batch_date, total_records, duration_ms),
        )
        conn.commit()
        print(f"📜 [Audit] run_id={run_id} 기록 완료")
        return run_id

    # ---------------------------------------------------------------- orchestrated (standalone/backcompat)
    def run_e2e_batch(self, batch_date: str, staging_dir: str | None = None) -> dict:
        t0 = datetime.now()
        conn = self.connect()
        try:
            backend = "PostgreSQL" if self.is_pg else "sqlite"
            print(f"🌟 [Month 2 Engine] batch_date={batch_date} E2E 배치 시작 (DW={backend})")
            self.init_schema(conn)
            valid = self.stage_and_validate(batch_date, staging_dir)
            self.load_dim_scd2(conn, batch_date)
            loaded = self.load_fact_incremental(conn, batch_date, valid)
            self.run_quality_gate(conn)
            self.check_volume_anomaly(conn, batch_date)
            duration = int((datetime.now() - t0).total_seconds() * 1000)
            run_id = self.write_audit_log(conn, batch_date, loaded, duration)
            print(f"✅ [SUCCESS] {loaded}건 적재 (소요 {duration}ms)")
            return {"run_id": run_id, "status": "SUCCESS", "records": loaded}
        finally:
            conn.close()


if __name__ == "__main__":
    Month2BatchPipeline().run_e2e_batch("2026-08-30")
