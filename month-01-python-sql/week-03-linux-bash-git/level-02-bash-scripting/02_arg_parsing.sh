#!/usr/bin/env bash
# ==============================================================================
# Level 2-2: getopts를 활용한 CLI 인자(옵션) 파싱
# 사용 기술: getopts, case/esac, 기본값 세팅, 사용법(Help) 출력
# 설명: 데이터 파이프라인 스크립트에 날짜(-d), 환경(-e), 건수(-l) 옵션을 전달받아 실행합니다.
# ==============================================================================
set -euo pipefail

# 기본값 설정
TARGET_DATE=$(date '+%Y-%m-%d')
ENV="dev"
LIMIT=100

usage() {
    echo "사용법: $0 [-d TARGET_DATE] [-e ENV] [-l LIMIT] [-h]"
    echo ""
    echo "옵션:"
    echo "  -d TARGET_DATE  처리 대상 날짜 (기본값: 오늘 날짜 YYYY-MM-DD)"
    echo "  -e ENV          실행 환경 [dev, staging, prod] (기본값: dev)"
    echo "  -l LIMIT        추출 데이터 최대 건수 (기본값: 100)"
    echo "  -h              도움말 출력"
    exit 1
}

# getopts를 이용한 옵션 파싱
while getopts "d:e:l:h" opt; do
    case "${opt}" in
        d) TARGET_DATE="${OPTARG}" ;;
        e) 
            ENV="${OPTARG}"
            if [[ ! "${ENV}" =~ ^(dev|staging|prod)$ ]]; then
                echo "🚨 에러: 허용되지 않는 환경입니다: ${ENV} (dev, staging, prod 중 선택)" >&2
                exit 1
            fi
            ;;
        l) LIMIT="${OPTARG}" ;;
        h) usage ;;
        *) usage ;;
    esac
done
shift $((OPTIND -1))

echo "=========================================="
echo "🚀 데이터 수집 파이프라인 실행 파라미터"
echo "=========================================="
echo "📅 대상 날짜 (Date)  : ${TARGET_DATE}"
echo "🌐 실행 환경 (Env)   : ${ENV}"
echo "🔢 최대 건수 (Limit) : ${LIMIT}"
echo "=========================================="

echo "동작 시뮬레이션: ${ENV} 환경에서 ${TARGET_DATE} 일자 데이터 ${LIMIT}건 추출 완료!"
