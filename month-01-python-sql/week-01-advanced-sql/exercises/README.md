# Week 01 실습 과제 채점기 & 정답

[Week 01 README](../README.md)의 **🛠️ 실습 과제** 4개를 자동으로 채점합니다.
모든 명령은 `week-01-advanced-sql/` 폴더에서 실행합니다. 추가 패키지는 필요 없습니다(Python 3.10+ 표준 라이브러리 `sqlite3`).

| 과제 | 채점 대상 (기본값) | 채점 명령 |
| --- | --- | --- |
| Exercise 1 - Category Top-N | `level-01-basic-analysis/02_window_ranking_dedup.sql` 수정 | `python3 exercises/check.py ex1` |
| Exercise 2 - 10분 세션 기준 | `level-02-business-patterns/01_sessionization_gaps.sql` 수정 | `python3 exercises/check.py ex2` |
| Exercise 3 - Point-in-Time 스냅샷 | `exercises/work/ex3_point_in_time_snapshot.sql` 작성 | `python3 exercises/check.py ex3` |
| Exercise 4 - 실행 계획 비교 | `level-04-tuning-explain/03_anti_pattern_refactoring.sql` | `python3 exercises/check.py ex4` |

- 다른 파일을 채점하려면 `--file 경로`를 붙입니다. 예: `python3 exercises/check.py ex1 --file my_top2.sql`
- 전체 채점: `python3 exercises/check.py --all`
- 정답 확인: [`solutions/`](./solutions) 폴더와 해설 [`solutions/ANSWERS.md`](./solutions/ANSWERS.md). 먼저 스스로 풀어 본 뒤 여세요.

> ⚠️ 채점은 레슨 러너와 같은 **인메모리 SQLite**에서 수행됩니다. PostgreSQL 호환성까지 보장하지 않으며,
> Exercise 4의 실제 실행 시간·buffer hit 비교는 PostgreSQL에서 직접 `EXPLAIN (ANALYZE, BUFFERS)`로 확인해야 합니다.
> 채점기는 SQLite `EXPLAIN QUERY PLAN`으로 Full SCAN vs Index SEARCH 여부만 대신 확인합니다.
