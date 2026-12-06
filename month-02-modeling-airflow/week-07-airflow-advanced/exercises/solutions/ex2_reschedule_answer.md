# Week 07 Level 2 과제 모범 답안: `mode='reschedule'` 과 워커 슬롯

## poke 모드 (기본값)
센서 태스크가 시작되면 워커 슬롯(Celery 워커 프로세스, LocalExecutor 병렬 슬롯) 하나를 잡은 채로 `poke_interval`(예: 10초)마다 파일 존재를 확인하고, 그 사이에는 `sleep` 합니다. 파일이 5분 뒤에 도착하면 그 5분 내내 슬롯이 "아무 일도 하지 않으면서" 점유됩니다. 센서가 여러 개 동시에 돌면 실제 ETL 태스크가 쓸 슬롯이 남지 않는 **Worker Starvation(슬롯 고갈)** 이 발생합니다.

## reschedule 모드
1. 센서가 한 번 확인(poke)하고 조건이 거짓이면 예외(`AirflowRescheduleException`)를 내고 **즉시 종료**합니다.
2. 태스크 상태는 `up_for_reschedule`가 되고, 메타DB `task_reschedule` 테이블에 "다음 확인 시각 = 지금 + poke_interval"이 기록됩니다.
3. 대기하는 동안 **워커 슬롯은 반납**되어 다른 태스크가 사용합니다.
4. 스케줄러가 예약 시각이 되면 센서를 다시 큐에 넣고, 새 슬롯에서 다시 한 번 확인합니다. `timeout`은 첫 시도 시각부터 누적 계산되므로 무한 대기하지 않습니다.

## 트레이드오프와 Deferrable Operator
- reschedule은 확인할 때마다 프로세스 기동·DB 기록 비용이 들므로, `poke_interval`이 매우 짧은(수 초) 센서에는 poke가 오히려 효율적입니다. 분 단위 이상 대기에는 reschedule이 적합합니다.
- **Deferrable Operator**(예: `FileSensorAsync`, `deferrable=True`)는 대기를 Triggerer 데몬의 asyncio 이벤트 루프에 맡깁니다. 워커 슬롯을 전혀 쓰지 않고, 확인 때마다 프로세스를 새로 띄우지도 않아 수천 개 센서를 적은 자원으로 대기시킬 수 있습니다. 단, Triggerer 프로세스를 별도로 운영해야 합니다.
