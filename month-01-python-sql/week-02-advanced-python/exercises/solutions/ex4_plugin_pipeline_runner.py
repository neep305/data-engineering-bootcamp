#!/usr/bin/env python3
"""
Level 4 - 실습 03: 플러그인 레지스트리 아키텍처 기반 다중 소스 ETL 파이프라인 엔진

[Week 02 Exercise 4 정답] kafka_stream 추출기 플러그인 등록 (엔진 코드는 수정하지 않음 = 개방-폐쇄 원칙)
"""
from typing import Dict, Any, Type, List

class PluginRegistry:
    """플러그인 등록 및 팩토리 패턴 관리자"""
    _extractors: Dict[str, Any] = {}
    _loaders: Dict[str, Any] = {}

    @classmethod
    def register_extractor(cls, name: str):
        def decorator(subclass):
            cls._extractors[name] = subclass
            return subclass
        return decorator

    @classmethod
    def register_loader(cls, name: str):
        def decorator(subclass):
            cls._loaders[name] = subclass
            return subclass
        return decorator

    @classmethod
    def get_extractor(cls, name: str):
        if name not in cls._extractors:
            raise ValueError(f"등록되지 않은 추출기: {name}")
        return cls._extractors[name]()

    @classmethod
    def get_loader(cls, name: str):
        if name not in cls._loaders:
            raise ValueError(f"등록되지 않은 적재기: {name}")
        return cls._loaders[name]()

# --- 플러그인 등록부 ---
@PluginRegistry.register_extractor("csv_source")
class CsvSourceExtractor:
    def extract(self) -> List[dict]:
        print("  📥 [CsvSource] CSV 파일로부터 2건 추출")
        return [{"source": "CSV", "value": 1500}, {"source": "CSV", "value": 2500}]

@PluginRegistry.register_extractor("rest_api_source")
class RestApiExtractor:
    def extract(self) -> List[dict]:
        print("  📥 [RestApiSource] 외부 REST API로부터 2건 추출")
        return [{"source": "API", "value": 8000}, {"source": "API", "value": 12000}]

@PluginRegistry.register_extractor("kafka_stream")
class KafkaStreamExtractor:
    """Kafka 토픽에서 메시지 배치를 소비하는 추출기 (실습용: 브로커 대신 고정 메시지 사용)"""
    topic = "orders.events"

    def extract(self) -> List[dict]:
        messages = [
            {"source": "KAFKA", "topic": self.topic, "partition": 0, "offset": 101, "value": 3200},
            {"source": "KAFKA", "topic": self.topic, "partition": 1, "offset": 57, "value": 4100},
            {"source": "KAFKA", "topic": self.topic, "partition": 0, "offset": 102, "value": 990},
        ]
        print(f"  📥 [KafkaStream] {self.topic} 토픽에서 {len(messages)}건 소비")
        return messages

@PluginRegistry.register_loader("postgres_dw")
class PostgresDwLoader:
    def load(self, data: List[dict]):
        print(f"  💾 [PostgresDw] PostgreSQL 웨어하우스에 {len(data)}건 적재 완료")

@PluginRegistry.register_loader("s3_parquet")
class S3ParquetLoader:
    def load(self, data: List[dict]):
        print(f"  ☁️ [S3Parquet] S3 버킷에 Parquet 형식으로 {len(data)}건 업로드 완료")

# --- 파이프라인 실행 엔진 ---
def run_dynamic_pipeline(source_type: str, target_type: str):
    print(f"\n⚙️ [엔진 구동] Source={source_type} ➔ Target={target_type}")
    extractor = PluginRegistry.get_extractor(source_type)
    loader = PluginRegistry.get_loader(target_type)

    data = extractor.extract()
    # 공통 정제 로직
    for item in data:
        item["processed"] = True
    loader.load(data)

def main():
    print("=" * 70)
    print("🚀 [Plugin Architecture] 다중 소스/타겟 플러그인 파이프라인 엔진 실습")
    print("=" * 70)

    # 설정값에 따라 동적으로 파이프라인 조립 및 실행
    run_dynamic_pipeline(source_type="csv_source", target_type="postgres_dw")
    run_dynamic_pipeline(source_type="rest_api_source", target_type="s3_parquet")
    run_dynamic_pipeline(source_type="kafka_stream", target_type="postgres_dw")

    print("\n🎉 Level 4 - 03 실습 완료!")

if __name__ == "__main__":
    main()
