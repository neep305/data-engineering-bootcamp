#!/usr/bin/env bash
# ==============================================================================
# Level 3-1: 데이터베이스 백업 및 무결성(Checksum) 검증 파이프라인
# 사용 기술: sqlite3/pg_dump, gzip, shasum/sha256sum, trap
# 설명: DB 덤프를 생성하고 즉시 압축 후 SHA256 체크섬을 생성하여 백업 파일의 변조/손상을 방지합니다.
# ==============================================================================
set -euo pipefail

BACKUP_DIR="./db_backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
MOCK_DB="${BACKUP_DIR}/production_sample.db"
BACKUP_FILE="${BACKUP_DIR}/backup_${TIMESTAMP}.sql.gz"
CHECKSUM_FILE="${BACKUP_FILE}.sha256"

mkdir -p "${BACKUP_DIR}"

echo "=== 1. 시뮬레이션용 SQLite DB 생성 ==="
sqlite3 "${MOCK_DB}" << 'EOF'
CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, email TEXT);
INSERT INTO users (name, email) VALUES ('Alice', 'alice@example.com');
INSERT INTO users (name, email) VALUES ('Bob', 'bob@example.com');
EOF
echo "✅ 샘플 DB 생성 완료: ${MOCK_DB}"
echo ""

echo "=== 2. DB 덤프 및 스트리밍 gzip 압축 실행 ==="
# sqlite3 .dump 또는 pg_dump 출력 스트림을 파이프로 연결하여 즉시 압축
sqlite3 "${MOCK_DB}" .dump | gzip > "${BACKUP_FILE}"
echo "✅ 백업 파일 생성 완료: ${BACKUP_FILE} (크기: $(ls -lh "${BACKUP_FILE}" | awk '{print $5}'))"
echo ""

echo "=== 3. SHA-256 체크섬 생성 및 무결성 검증 ==="
if command -v sha256sum > /dev/null 2>&1; then
    sha256sum "${BACKUP_FILE}" > "${CHECKSUM_FILE}"
elif command -v shasum > /dev/null 2>&1; then
    shasum -a 256 "${BACKUP_FILE}" > "${CHECKSUM_FILE}"
fi
echo "생성된 체크섬:"
cat "${CHECKSUM_FILE}"
echo ""

echo "=== 4. 백업 파일 검증 (Gzip 무결성 테스트) ==="
gzip -t "${BACKUP_FILE}"
echo "✅ 백업 파일의 gzip 무결성 검사(Test Integrity) 통과!"
echo ""

echo "=== 5. 테스트 디렉토리 정리 ==="
rm -rf "${BACKUP_DIR}"
echo "✅ Level 3-1 완료!"
