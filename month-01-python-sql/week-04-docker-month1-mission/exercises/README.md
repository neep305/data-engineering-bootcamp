# Week 04 실습 과제 채점기 & 정답

[Week 04 README](../README.md)의 **🛠️ 실습 과제** 4개를 채점합니다. `week-04-docker-month1-mission/` 폴더에서 실행합니다.

| 과제 | 채점 대상 (기본값) | 채점 명령 |
| --- | --- | --- |
| Level 1 - `./logs` 바인드 마운트 | `exercises/work/ex1_bind_mount_logs.sh` 작성 | `python3 exercises/check.py ex1` |
| Level 2 - Multi-stage 설치 경로 변경 & 용량 비교 | `level-02-dockerfile-optimization/01_multistage_build/Dockerfile` 수정 | `python3 exercises/check.py ex2` |
| Level 3 - healthcheck 간격 늘리기 | `level-03-compose-orchestration/02_etl_db_pipeline/docker-compose.yml` 수정 | `python3 exercises/check.py ex3` |
| Level 4 - Month 1 E2E 종합 미션 | `level-04-month1-production-pipeline/03_full_month1_pipeline/run_e2e_pipeline.sh` | `python3 exercises/check.py ex4` |

채점은 두 단계입니다.

1. **정적 검사** (Docker 없이 가능, `--static-only`): 스크립트·Dockerfile·compose 파일에 과제 요구사항이 반영됐는지 확인합니다. compose 파싱에 `PyYAML`이 필요합니다.
2. **실행 검사** (Docker 데몬이 있으면 자동 수행): 실제로 컨테이너를 띄워 결과를 확인합니다.
   - ex1: 호스트 `./logs`에 컨테이너가 쓴 로그가 생기는지
   - ex2: 단일 단계 이미지([`Dockerfile.single`](./solutions/ex2_multistage/Dockerfile.single))와 용량을 비교해 Multi-stage가 더 작은지
   - ex3: ETL 컨테이너 시작 시각이 DB의 첫 healthy 판정 이후인지(`docker inspect`의 Health 로그와 StartedAt 비교)
   - ex4: `mart_asset_daily_prices` 적재 행과 `pipeline_execution_audit`의 SUCCESS 기록

실행 검사는 이미지 빌드·Postgres 기동 때문에 수 분 걸리며, 채점기가 만든 컨테이너·볼륨·이미지는 끝나면 정리합니다.
ex3·ex4는 포트 5433·5434를 사용하므로 같은 포트를 쓰는 다른 컨테이너를 먼저 내려 두세요.

정답과 해설: [`solutions/`](./solutions), [`solutions/ANSWERS.md`](./solutions/ANSWERS.md)
