#!/usr/bin/env bash
# ==============================================================================
# Level 4-2: DataOps Git Pre-commit Hook (민감정보 탐지 및 검증)
# 사용 기술: git hooks, grep, exit codes
# 설명: Git 커밋 직전 AWS Key, 비밀번호 등 민감정보가 소스 코드에 하드코딩되었는지 자동 검사합니다.
# ==============================================================================
set -euo pipefail

echo "=== DataOps Pre-commit Security & Quality Check ==="

# 검사할 민감정보 패턴 (AWS Access Key, Secret Key, Password 등)
SECRET_PATTERNS="(AKIA[0-9A-Z]{16}|password\s*=\s*['\"][^'\"]+['\"]|BEGIN RSA PRIVATE KEY)"

# 스테이징된 파일 목록 중 검사 대상 파일 (가상)
TEST_FILE="mock_pipeline.py"
cat << 'EOF' > "${TEST_FILE}"
import os

# 🚨 나쁜 예시: AWS 키 하드코딩 (커밋 차단 대상)
AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"

def run_job():
    print("Running job...")
EOF

echo "1. 스테이징된 코드 검사 중: ${TEST_FILE}"

if grep -E "${SECRET_PATTERNS}" "${TEST_FILE}" > /dev/null 2>&1; then
    echo ""
    echo "🚨 [COMMIT REJECTED] 보안 위반 사항이 발견되었습니다!"
    echo "---------------------------------------------------------"
    grep -n -E "${SECRET_PATTERNS}" "${TEST_FILE}"
    echo "---------------------------------------------------------"
    echo "💡 해결 방법: 비밀번호나 API 키는 .env 파일이나 환경 변수로 관리하세요."
    rm -f "${TEST_FILE}"
    echo "❌ 커밋이 안전하게 차단되었습니다."
    exit 0 # 예시 실행 스크립트이므로 0으로 종료하되 차단 로직 시연
else
    echo "✅ 보안 검사 통과! 안전하게 커밋을 진행합니다."
    rm -f "${TEST_FILE}"
fi
echo "✅ Level 4-2 완료!"
