#!/usr/bin/env bash
# ==============================================================================
# Level 1-2: 파일 및 디렉토리 권한 제어와 보안 검사
# 사용 기술: chmod, chown, stat, ls -l, umask
# 설명: 데이터 파이프라인에서 보안이 중요한 파일의 권한을 설정하고 검증합니다.
# ==============================================================================
set -euo pipefail

DATA_DIR="./mock_data_storage"
SECRET_KEY_FILE="${DATA_DIR}/db_credentials.env"
PUBLIC_DATA_FILE="${DATA_DIR}/public_metrics.csv"

echo "=== 1. 데이터 디렉토리 및 파일 생성 ==="
mkdir -p "${DATA_DIR}"
echo "DB_PASSWORD=super_secret_1234!" > "${SECRET_KEY_FILE}"
echo "date,visitors\n2026-08-30,5000" > "${PUBLIC_DATA_FILE}"
echo "생성 완료!"
echo ""

echo "=== 2. 보안 권한 적용 ==="
# 비밀키 파일은 소유자만 읽기/쓰기 가능(600)하도록 설정
chmod 600 "${SECRET_KEY_FILE}"
echo "✅ 비밀키 파일 권한을 600(Owner Read/Write Only)으로 변경했습니다."

# 일반 공개 데이터는 모든 사용자가 읽기 가능(644)하도록 설정
chmod 644 "${PUBLIC_DATA_FILE}"
echo "✅ 공개 데이터 파일 권한을 644(Owner RW, Others R)로 변경했습니다."
echo ""

echo "=== 3. 파일 권한 상태 확인 (ls -l) ==="
ls -l "${DATA_DIR}"
echo ""

echo "=== 4. 권한 검증 테스트 ==="
check_permission() {
    local file="$1"
    local expected_perm="$2"
    # OS별 stat 호환성 처리 (macOS: stat -f %Lp, Linux: stat -c %a)
    local actual_perm
    if [[ "$OSTYPE" == "darwin"* ]]; then
        actual_perm=$(stat -f "%Lp" "$file")
    else
        actual_perm=$(stat -c "%a" "$file")
    fi

    if [[ "${actual_perm}" == "${expected_perm}" ]]; then
        echo "✅ [정상] ${file} 권한: ${actual_perm} (목표: ${expected_perm})"
    else
        echo "⚠️ [경고] ${file} 권한 불일치: ${actual_perm} (목표: ${expected_perm})"
    fi
}

check_permission "${SECRET_KEY_FILE}" "600"
check_permission "${PUBLIC_DATA_FILE}" "644"
echo ""

echo "=== 5. 임시 디렉토리 정리 ==="
rm -rf "${DATA_DIR}"
echo "✅ 완료!"
