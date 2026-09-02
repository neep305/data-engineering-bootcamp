#!/usr/bin/env python3
"""
Week 07 - Level 2 - 실습 02: ExternalTaskSensor를 활용한 크로스 DAG 의존성 연결
"""
def check_upstream_dag_status(external_dag_id: str, external_task_id: str, execution_date: str) -> bool:
    print(f"📡 [ExternalTaskSensor] 외부 DAG 상태 검사: {external_dag_id}.{external_task_id} (Date: {execution_date})")
    # 상위 마스터 데이터 생성 DAG가 SUCCESS인지 메타 DB 조회 시뮬레이션
    is_upstream_success = True
    if is_upstream_success:
        print("  🟢 상위 DAG의 태스크가 성공(SUCCESS)으로 완료됨을 확인! -> 현재 하위 DAG 실행 개시")
        return True
    return False

def main():
    print("=" * 70)
    print("🚀 [ExternalTaskSensor] DAG 간의 선후행 종속 관계 오케스트레이션")
    print("=" * 70)

    # 마케팅 집계 DAG가 원천 로그 ETL DAG의 완료를 대기
    check_upstream_dag_status(
        external_dag_id="upstream_raw_event_ingestion",
        external_task_id="finish_s3_upload",
        execution_date="2026-08-30"
    )

    print("\n🎉 Level 2 - 02 실습 완료!")

if __name__ == "__main__":
    main()
