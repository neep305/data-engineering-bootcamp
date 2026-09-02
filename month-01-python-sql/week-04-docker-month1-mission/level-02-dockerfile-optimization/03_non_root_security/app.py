#!/usr/bin/env python3
"""
보안 실행 계정 UID/GID 검증 스크립트
"""
import os
import sys

def main():
    uid = os.getuid()
    gid = os.getgid()
    
    print("=" * 60)
    print("🛡️ [Security Audit] 컨테이너 실행 계정 권한 점검")
    print("=" * 60)
    print(f"👤 Current UID : {uid}")
    print(f"👥 Current GID : {gid}")
    
    if uid == 0:
        print("⚠️ 경고: 현재 컨테이너가 'root(UID=0)'로 실행 중입니다!")
        print("   보안 취약점 발생 시 호스트 시스템 탈취 위험이 있습니다.")
        sys.exit(1)
    else:
        print("✅ 보안 합격: 컨테이너가 비특권 일반 사용자(UID > 0)로 안전하게 격리 실행 중입니다.")

if __name__ == "__main__":
    main()
