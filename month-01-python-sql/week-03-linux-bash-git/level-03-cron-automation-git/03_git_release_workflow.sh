#!/usr/bin/env bash
# ==============================================================================
# Level 3-3: Git 브랜치 관리 및 자동 릴리즈 태깅 워크플로우
# 사용 기술: git status, git tag, git log, conventional commits
# 설명: 현재 Git 저장소의 상태를 점검하고, 시맨틱 버저닝(Semantic Versioning) 태그를 생성합니다.
# ==============================================================================
set -euo pipefail

# 임시 테스트용 Git 저장소 생성
REPO_DIR=$(mktemp -d -t mock_git_repo_XXXXXX)

cleanup() {
    rm -rf "${REPO_DIR}"
}
trap cleanup EXIT

echo "=== 1. 시뮬레이션용 Git 저장소 생성 ==="
git init -q "${REPO_DIR}"
cd "${REPO_DIR}"

git config user.name "Data Engineer"
git config user.email "de@example.com"

echo "# Data Pipeline" > README.md
git add README.md
git commit -q -m "feat: initial data pipeline commit"

echo "print('v1.0.0')" > pipeline.py
git add pipeline.py
git commit -q -m "feat(ingest): add api ingestion module"
echo "✅ Git 저장소 초기화 및 커밋 2건 완료"
echo ""

echo "=== 2. 변경사항(Dirty State) 점검 ==="
if [ -n "$(git status --porcelain)" ]; then
    echo "🚨 커밋되지 않은 변경사항이 있습니다. 먼저 커밋하거나 stash 하세요."
    exit 1
else
    echo "✅ 작업 트리가 깨끗합니다 (Working tree clean)."
fi
echo ""

echo "=== 3. 릴리즈 태그 생성 및 검증 ==="
NEW_TAG="v1.0.0"
git tag -a "${NEW_TAG}" -m "Release version ${NEW_TAG}: Production Pipeline Launch"
echo "✅ 새 릴리즈 태그 생성 완료: ${NEW_TAG}"
echo ""

echo "=== 4. 최근 커밋 히스토리 및 태그 확인 ==="
git log --oneline --decorate -n 3
echo ""
echo "✅ Level 3-3 완료!"
