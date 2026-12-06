# Week 04 실습 과제 해설

## Level 1 ([정답](./ex1_bind_mount_logs.sh))
- `-v "$(pwd)/logs:/app/logs"`는 호스트 디렉토리를 컨테이너 경로에 그대로 겹쳐 놓습니다. 컨테이너가 쓰는 즉시 호스트 파일이 바뀌므로(같은 inode) 실행 중에도 `tail -f logs/pipeline.log`로 볼 수 있습니다.
- `--user "$(id -u):$(id -g)"`를 빼면 파일이 root 소유로 생겨 호스트에서 지우지 못하는 문제가 생깁니다(Linux).
- Named Volume과 달리 바인드 마운트는 호스트 경로 구조에 의존하므로, 운영 환경에서는 로그를 stdout으로 내보내고 로그 수집기가 가져가게 하는 방식이 더 일반적입니다.

## Level 2 ([정답 Dockerfile](./ex2_multistage/Dockerfile), [비교 스크립트](./ex2_multistage/compare_sizes.sh))
- `pip install --prefix=/install`로 패키지를 한 디렉토리에 모은 뒤 `COPY --from=builder /install /usr/local`로 옮기면 `PATH`/`PYTHONPATH` 설정 없이 동작하고, 비root 사용자로 바꿔도 `/root/.local` 권한 문제가 없습니다.
- 용량 비교: 단일 단계 이미지는 `build-essential`, `libpq-dev`(수백 MB)가 남습니다. Multi-stage는 런타임에 `libpq5`와 설치된 패키지만 남기므로 일반적으로 수백 MB 줄어듭니다. 실제 수치는 `bash exercises/solutions/ex2_multistage/compare_sizes.sh`로 확인하세요.

## Level 3 ([정답](./ex3_etl_db_pipeline/docker-compose.yml))
- `interval: 10s`로 늘리면 DB가 1~2초 만에 준비돼도 첫 healthcheck가 10초 뒤에 실행되므로 ETL 시작이 그만큼 늦어집니다. 로그에서 `database system is ready to accept connections` 이후 약 10초 뒤에 `ETL 작업 시작`이 찍히는 것을 확인하세요.
- `start_period`는 초기화 시간 동안의 실패를 `retries`에 세지 않는 유예 기간입니다. 간격을 늘리는 대신 `interval`은 짧게, `start_period`는 넉넉하게 두는 것이 실무에서 더 빠르고 안전합니다.
- `depends_on`만 쓰면(조건 없이) DB 프로세스가 "시작"만 하면 ETL이 바로 뜨므로 `Connection refused`가 납니다.

## Level 4
- 별도 정답 코드 없이 레슨 스크립트를 실행하는 미션입니다. 성공 시 `mart_asset_daily_prices`에 5개 자산(BTC, ETH, SOL, BNB, XRP. 외부 API 차단 시 내장 Mock 데이터)과 `pipeline_execution_audit`에 `SUCCESS` 행이 1건 보입니다.
- 스크립트를 두 번 실행해도 행 수가 늘지 않는 것(UPSERT 멱등성)까지 확인하면 만점입니다.
