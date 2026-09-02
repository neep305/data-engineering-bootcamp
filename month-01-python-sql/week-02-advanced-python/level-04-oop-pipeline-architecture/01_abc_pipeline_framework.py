#!/usr/bin/env python3
"""
Level 4 - 실습 01: 추상 기본 클래스(ABC) 기반 ETL 파이프라인 프레임워크 설계
"""
from abc import ABC, abstractmethod
from typing import Any, List, Dict

# 1. 추상 기반 클래스 (인터페이스 규약 정의)
class BaseExtractor(ABC):
    @abstractmethod
    def extract(self) -> List[Dict[str, Any]]:
        """원천 소스로부터 데이터 추출"""
        pass

class BaseTransformer(ABC):
    @abstractmethod
    def transform(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """데이터 정제 및 비즈니스 로직 적용"""
        pass

class BaseLoader(ABC):
    @abstractmethod
    def load(self, processed_data: List[Dict[str, Any]]) -> int:
        """타겟 저장소에 적재"""
        pass

# 2. 파이프라인 오케스트레이터 (의존성 주입)
class EtlPipeline:
    def __init__(self, extractor: BaseExtractor, transformer: BaseTransformer, loader: BaseLoader):
        self.extractor = extractor
        self.transformer = transformer
        self.loader = loader

    def run(self):
        print(f"🚀 [{self.__class__.__name__}] 파이프라인 실행 시작")
        raw = self.extractor.extract()
        transformed = self.transformer.transform(raw)
        count = self.loader.load(transformed)
        print(f"✅ [{self.__class__.__name__}] 파이프라인 완료 (총 {count}건 적재)\n")

# 3. 구체 클래스 구현 (Mock)
class MockUserApiExtractor(BaseExtractor):
    def extract(self) -> List[Dict[str, Any]]:
        print("  📥 [Extractor] 가상 유저 API로부터 3건 추출")
        return [
            {"id": "U1", "raw_name": "  alice kim ", "status": "active"},
            {"id": "U2", "raw_name": "BOB LEE", "status": "inactive"},
            {"id": "U3", "raw_name": "charlie park", "status": "active"}
        ]

class UserDataTransformer(BaseTransformer):
    def transform(self, raw_data: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        print("  🧹 [Transformer] 이름 포맷팅 및 활성 유저 필터링")
        result = []
        for row in raw_data:
            if row["status"] == "active":
                result.append({
                    "user_id": row["id"],
                    "clean_name": row["raw_name"].strip().title(),
                    "is_active": True
                })
        return result

class ConsoleDwLoader(BaseLoader):
    def load(self, processed_data: List[Dict[str, Any]]) -> int:
        print("  💾 [Loader] 데이터 웨어하우스 적재 결과:")
        for r in processed_data:
            print(f"    • {r}")
        return len(processed_data)

def main():
    print("=" * 70)
    print("🚀 [ABC Framework] 객체지향 ETL 파이프라인 인터페이스 실습")
    print("=" * 70)

    # 컴포넌트 조립 및 실행
    pipeline = EtlPipeline(
        extractor=MockUserApiExtractor(),
        transformer=UserDataTransformer(),
        loader=ConsoleDwLoader()
    )
    pipeline.run()
    print("🎉 Level 4 - 01 실습 완료!")

if __name__ == "__main__":
    main()
