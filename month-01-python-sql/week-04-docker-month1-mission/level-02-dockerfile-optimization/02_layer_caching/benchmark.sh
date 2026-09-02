#!/usr/bin/env bash
# ==============================================================================
# Level 2 - 실습 02: Docker Layer Caching 벤치마크 테스트
# ==============================================================================
set -euo pipefail

cd "$(dirname "$0")"

echo "=========================================================="
echo "🧪 [Step 1] 캐시 최적화 Dockerfile (Dockerfile.good) 초기 빌드"
echo "=========================================================="
docker build -f Dockerfile.good -t cache-test-good:latest .

echo ""
echo "=========================================================="
echo "⚡ [Step 2] 소스 코드 수정 후 재빌드 (Layer Caching 효과 검증)"
echo "=========================================================="
# 소스코드에 주석 한 줄 추가하여 변경 발생
echo "# Modified timestamp: $(date +%s)" >> app.py

echo "⏱️ Dockerfile.good 재빌드 (pip install 단계가 CACHED 되는지 확인):"
docker build -f Dockerfile.good -t cache-test-good:latest .

echo ""
echo "💡 확인: pip install 단계가 '[internal] load build context' 이후 재실행되지 않고"
echo "   'CACHED'로 처리되어 0.5초 만에 빌드가 완료되는 것을 확인할 수 있습니다."
echo "🎉 Level 2 - 02 실습 완료!"
