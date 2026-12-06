#!/usr/bin/env python3
"""
Week 02 실습 과제 자동 채점기 (Exercise Checker)

사용법 (week-02-advanced-python 폴더 기준):
  python3 exercises/check.py ex1                   # 내가 수정한 레슨 파일 채점
  python3 exercises/check.py ex2 --file my.py      # 특정 파일 채점
  python3 exercises/check.py --all --solutions     # 정답 파일(solutions/)로 채점기 자체 검증 (CI 용)

채점기는 대상 파일을 모듈로 import 하여 동작(behavior)을 검사합니다. 네트워크와 실제 sleep 은 사용하지 않습니다.
"""
import argparse
import contextlib
import importlib.util
import inspect
import io
import itertools
import os
import sys
from datetime import datetime

WEEK_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SOL_DIR = os.path.join(WEEK_DIR, "exercises", "solutions")


class CheckFailed(AssertionError):
    pass


def expect(cond, msg):
    if not cond:
        raise CheckFailed(msg)


def load_module(path):
    expect(os.path.exists(path), f"파일을 찾을 수 없습니다: {path}")
    name = "exercise_target_" + os.path.splitext(os.path.basename(path))[0].replace("-", "_")
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod  # dataclass 등 sys.modules 조회가 필요한 기능 대비
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            spec.loader.exec_module(mod)
    except Exception as e:  # 학습자 코드의 문법/임포트 오류를 친절하게 보고
        raise CheckFailed(f"모듈 import 실패: {type(e).__name__}: {e}")
    return mod


def quiet(fn, *a, **kw):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **kw)


# ------------------------------------------------------------------------------
# Exercise 1 - Level 1: payment_method 필드 & 기본값 'CARD'
# ------------------------------------------------------------------------------
BASE_PAYLOAD = {
    "tx_id": "TX-1", "user_id": "USR-1", "amount": "1000", "currency": "krw",
    "transacted_at": "2026-08-30T15:30:00", "merchant_category": "BOOKS",
}


def check_ex1(path):
    mod = load_module(path)
    cls = getattr(mod, "UserTransaction", None)
    expect(cls is not None, "UserTransaction 클래스가 없습니다.")
    fields = getattr(cls, "__dataclass_fields__", {})
    expect("payment_method" in fields, "UserTransaction 에 payment_method 필드가 없습니다.")
    expect(fields["payment_method"].type in (str, "str"), "payment_method 의 타입 힌트는 str 이어야 합니다.")

    unknown = cls.from_raw_payload({**BASE_PAYLOAD, "payment_method": "BITCOIN_XYZ"})
    expect(unknown.payment_method == "CARD", f"알 수 없는 결제수단은 'CARD' 여야 하는데 {unknown.payment_method!r} 입니다.")
    missing = cls.from_raw_payload(dict(BASE_PAYLOAD))
    expect(missing.payment_method == "CARD", "payment_method 키가 없을 때도 'CARD' 로 기본 설정해야 합니다.")
    card = cls.from_raw_payload({**BASE_PAYLOAD, "payment_method": "CARD"})
    expect(card.payment_method == "CARD", "'CARD' 입력은 그대로 유지되어야 합니다.")

    # 허용 결제수단 상수(set/tuple/list/frozenset/Enum)가 있으면 CARD 외 값이 보존되는지 확인
    allowed = None
    for attr, val in list(vars(mod).items()) + list(vars(cls).items()):
        if "PAYMENT" in attr.upper() and isinstance(val, (set, frozenset, tuple, list)) and val:
            allowed = [v for v in val if isinstance(v, str) and v != "CARD"]
            break
    if allowed:
        other = cls.from_raw_payload({**BASE_PAYLOAD, "payment_method": allowed[0]})
        expect(other.payment_method == allowed[0], f"허용된 결제수단 {allowed[0]!r} 이 보존되지 않았습니다.")
    expect(isinstance(missing.to_dict(), dict) and "payment_method" in missing.to_dict(),
           "to_dict() 결과에 payment_method 가 포함되어야 합니다.")
    return "payment_method 필드 추가 및 미인식 값 → 'CARD' 기본값 처리 확인"


# ------------------------------------------------------------------------------
# Exercise 2 - Level 2: filter_anomaly_amounts 제너레이터 단계
# ------------------------------------------------------------------------------
def check_ex2(path):
    mod = load_module(path)
    fn = getattr(mod, "filter_anomaly_amounts", None)
    expect(fn is not None, "filter_anomaly_amounts 함수가 없습니다.")
    expect(inspect.isgeneratorfunction(fn), "filter_anomaly_amounts 는 yield 를 사용하는 제너레이터 함수여야 합니다.")

    sample = [{"amount": a} for a in (100, 50000, 50001, 69900, 0)]
    kept = [e["amount"] for e in fn(iter(sample))]
    expect(kept == [100, 50000, 0], f"50,000원 초과 거래만 제외해야 합니다. 기대 [100, 50000, 0], 결과 {kept}")

    # 지연 평가: 무한 스트림에서도 앞부분만 꺼낼 수 있어야 함
    infinite = ({"amount": i % 60000} for i in itertools.count())
    head = list(itertools.islice(fn(infinite), 5))
    expect(len(head) == 5, "무한 스트림에서도 동작하도록 지연 평가(yield)해야 합니다.")

    src = inspect.getsource(mod.main)
    expect("filter_anomaly_amounts(" in src, "main() 의 스트리밍 파이프라인에 filter_anomaly_amounts 단계를 연결하세요.")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        mod.main()
    expected = sum(1 for e in mod.generate_raw_event_stream(100000)
                   if e["status"] == "SUCCESS" and e["amount"] <= 50000)
    expect(f"{expected:,}건" in out.getvalue(),
           f"main() 실행 결과의 처리 건수가 {expected:,}건이어야 합니다 (성공 + 50,000원 이하).")
    return f"이상 금액 필터 제너레이터 연결 확인 (유효 이벤트 {expected:,}건)"


# ------------------------------------------------------------------------------
# Exercise 3 - Level 3: 4xx 즉시 중단 / 5xx·타임아웃 재시도
# ------------------------------------------------------------------------------
class FakeHTTPError(Exception):
    """requests.HTTPError 처럼 status_code 속성과 'HTTP <code>' 메시지를 가진 테스트용 예외"""

    def __init__(self, status_code, reason):
        super().__init__(f"HTTP {status_code} {reason}")
        self.status_code = status_code


def _flaky(errors, result="OK"):
    calls = []

    def call(attempt=None):
        calls.append(attempt)
        if len(calls) <= len(errors):
            raise errors[len(calls) - 1]
        return result
    return call, calls


def check_ex3(path):
    mod = load_module(path)
    retry = getattr(mod, "resilient_retry_with_backoff", None)
    expect(retry is not None, "resilient_retry_with_backoff 함수가 없습니다.")
    mod.time.sleep = lambda s: None  # 채점 시 실제 대기는 생략

    for code, reason in [(400, "Bad Request"), (401, "Unauthorized"), (404, "Not Found")]:
        fn, calls = _flaky([FakeHTTPError(code, reason)] * 5)
        try:
            quiet(retry, func=fn, max_retries=4, base_delay=0.01)
            raise CheckFailed(f"HTTP {code} 에서 예외가 다시 발생(raise)해야 합니다.")
        except CheckFailed:
            raise
        except Exception:
            pass
        expect(len(calls) == 1, f"HTTP {code} 는 재시도 없이 즉시 중단해야 하는데 {len(calls)}번 호출되었습니다.")

    for err in [FakeHTTPError(503, "Service Unavailable"), FakeHTTPError(500, "Internal Server Error"),
                TimeoutError("read timed out"), ConnectionResetError("HTTP 503 Server Unavailable")]:
        fn, calls = _flaky([err, err])
        res = quiet(retry, func=fn, max_retries=4, base_delay=0.01)
        expect(res == "OK" and len(calls) == 3,
               f"{type(err).__name__}({err}) 는 재시도되어 3번째에 성공해야 합니다 (호출 {len(calls)}회).")

    fn, calls = _flaky([TimeoutError("t")] * 10)
    try:
        quiet(retry, func=fn, max_retries=4, base_delay=0.01)
        raise CheckFailed("max_retries 를 초과하면 마지막 예외를 raise 해야 합니다.")
    except TimeoutError:
        pass
    expect(len(calls) == 4, f"max_retries=4 이면 최대 4번 호출해야 합니다 (호출 {len(calls)}회).")
    return "4xx 즉시 중단 / 5xx·타임아웃 재시도 / 최대 재시도 후 raise 확인"


# ------------------------------------------------------------------------------
# Exercise 4 - Level 4: kafka_stream 추출기 플러그인 등록
# ------------------------------------------------------------------------------
def check_ex4(path):
    mod = load_module(path)
    reg = getattr(mod, "PluginRegistry", None)
    expect(reg is not None, "PluginRegistry 가 없습니다.")
    expect("kafka_stream" in reg._extractors,
           '@PluginRegistry.register_extractor("kafka_stream") 로 등록된 추출기가 없습니다.')
    data = quiet(reg.get_extractor("kafka_stream").extract)
    expect(isinstance(data, list) and data and all(isinstance(d, dict) for d in data),
           "kafka_stream 추출기의 extract() 는 dict 레코드 리스트(1건 이상)를 반환해야 합니다.")
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        mod.run_dynamic_pipeline("kafka_stream", "postgres_dw")
    expect("PostgresDw" in out.getvalue(), 'run_dynamic_pipeline("kafka_stream", "postgres_dw") 가 적재 단계까지 실행되지 않았습니다.')
    return f"kafka_stream 플러그인 등록 및 postgres_dw 적재 파이프라인 실행 확인 ({len(data)}건)"


EXERCISES = {
    "ex1": (check_ex1, "level-01-clean-code-typing/01_type_hints_dataclass.py", "ex1_type_hints_dataclass.py"),
    "ex2": (check_ex2, "level-02-memory-streaming/01_generator_lazy_eval.py", "ex2_generator_lazy_eval.py"),
    "ex3": (check_ex3, "level-03-resilient-ingestion/02_exponential_backoff_retry.py", "ex3_exponential_backoff_retry.py"),
    "ex4": (check_ex4, "level-04-oop-pipeline-architecture/03_plugin_pipeline_runner.py", "ex4_plugin_pipeline_runner.py"),
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Week 02 실습 과제 채점기")
    ap.add_argument("exercise", nargs="?", choices=sorted(EXERCISES))
    ap.add_argument("--file", help="채점할 파이썬 파일 경로 (기본: 과제가 지정한 레슨 파일)")
    ap.add_argument("--all", action="store_true", help="모든 과제 채점")
    ap.add_argument("--solutions", action="store_true", help="solutions/ 정답 파일로 채점")
    args = ap.parse_args(argv)
    if not args.exercise and not args.all:
        ap.error("과제 번호(ex1~ex4) 또는 --all 을 지정하세요.")

    failed = 0
    for name in (sorted(EXERCISES) if args.all else [args.exercise]):
        fn, default_path, solution = EXERCISES[name]
        path = (os.path.abspath(args.file) if args.file else
                os.path.join(SOL_DIR, solution) if args.solutions else
                os.path.join(WEEK_DIR, default_path))
        try:
            print(f"✅ [{name}] PASS - {fn(path)}")
        except CheckFailed as e:
            failed += 1
            print(f"❌ [{name}] FAIL ({os.path.relpath(path, WEEK_DIR)})\n   {e}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
