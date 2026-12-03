#!/usr/bin/env python3
"""
Week 09 공통 설정: LocalStack(로컬 Docker 기반 AWS 에뮬레이터) 연결 헬퍼

- 실제 boto3 API를 호출하지만, 대상은 실제 AWS 계정이 아니라 localhost:4566 의 LocalStack 입니다.
- 따라서 비용이 전혀 들지 않으면서도 S3/IAM/STS/SQS/KMS API 동작은 "진짜"입니다.
- 실제 AWS로 전환하려면 endpoint_url 인자만 제거하고, 자격증명을 실제 키/IAM Role로 바꾸면 됩니다.
"""
import os
import boto3
from botocore.config import Config

# LocalStack 엔드포인트 (환경변수로 재정의 가능)
ENDPOINT_URL = os.environ.get("AWS_ENDPOINT_URL", "http://localhost:4566")
REGION = os.environ.get("AWS_DEFAULT_REGION", "us-east-1")

# boto3 1.36+ 는 S3 요청에 기본으로 CRC32 체크섬을 붙이는데, 구버전 LocalStack 은
# 이를 처리하지 못해 UploadPart 에서 "Checksum Type mismatch" 오류가 난다.
# 필요할 때만 체크섬을 계산/검증하도록 낮춰 호환성을 확보한다. (실제 AWS 에서도 유효)
_BOTO_CFG = Config(
    request_checksum_calculation="when_required",
    response_checksum_validation="when_required",
)

# LocalStack 은 자격증명 검증을 하지 않으므로 더미 값("test")을 사용합니다.
_COMMON = dict(
    endpoint_url=ENDPOINT_URL,
    aws_access_key_id="test",
    aws_secret_access_key="test",
    region_name=REGION,
)


def client(service: str, **overrides):
    """LocalStack 을 가리키는 boto3 client 생성."""
    kwargs = dict(_COMMON)
    kwargs.setdefault("config", _BOTO_CFG)
    kwargs.update(overrides)
    return boto3.client(service, **kwargs)


def client_with_credentials(service: str, creds: dict, **overrides):
    """STS AssumeRole 로 발급받은 임시 자격증명으로 client 생성 (Level 3용)."""
    kwargs = dict(
        endpoint_url=ENDPOINT_URL,
        region_name=REGION,
        aws_access_key_id=creds["AccessKeyId"],
        aws_secret_access_key=creds["SecretAccessKey"],
        aws_session_token=creds["SessionToken"],
        config=_BOTO_CFG,
    )
    kwargs.update(overrides)
    return boto3.client(service, **kwargs)
