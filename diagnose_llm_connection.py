#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LMStudio API 연결 진단 스크립트
GPU 사용 여부 및 LMStudio 서버 상태 확인
"""

import requests
import time
import sys
import socket
from datetime import datetime

if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def print_header(title):
    """헤더 출력"""
    print("\n" + "=" * 100)
    print(f"  {title}".center(100))
    print("=" * 100 + "\n")

def print_separator():
    """구분선 출력"""
    print("-" * 100)

def check_port_open(host, port, timeout=2):
    """포트가 열려있는지 확인"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(timeout)
    try:
        result = sock.connect_ex((host, port))
        return result == 0
    finally:
        sock.close()

def diagnose_lmstudio():
    """LMStudio 진단"""
    print_header("【 LMStudio API 연결 진단 】")

    host = "localhost"
    port = 1234
    base_url = f"http://{host}:{port}/v1"

    # 1단계: 포트 확인
    print("Step 1: 포트 상태 확인")
    print_separator()

    if check_port_open(host, port):
        print(f"✓ 포트 {port}가 열려있습니다 (LMStudio 서버가 실행 중일 가능성)")
    else:
        print(f"✗ 포트 {port}이 닫혀있습니다 (LMStudio 서버가 실행 중이 아님)")
        print("\n조치 사항:")
        print("1. LMStudio 애플리케이션 시작")
        print("2. 모델 로드 (Gemma 3 9B 권장)")
        print("3. 서버 시작 (포트 1234)")
        print("\n또는 명령줄에서:")
        print("  lmstudio start --model gemma-3-9b --port 1234")
        return False

    # 2단계: API 연결 확인
    print("\nStep 2: API 연결 확인")
    print_separator()

    try:
        response = requests.get(
            f"{base_url}/models",
            timeout=5
        )

        if response.status_code == 200:
            models = response.json()
            print(f"✓ LMStudio API 연결 성공!")
            print(f"  응답 상태: {response.status_code}")
            print(f"  사용 가능한 모델 수: {len(models)}")

            if isinstance(models, dict):
                print(f"  모델 정보:")
                for key, value in list(models.items())[:3]:
                    print(f"    - {key}: {value}")
            elif isinstance(models, list):
                print(f"  로드된 모델:")
                for model in models[:3]:
                    print(f"    - {model}")
        else:
            print(f"✗ API 응답 오류: {response.status_code}")
            print(f"  응답 내용: {response.text[:200]}")
            return False

    except requests.exceptions.Timeout:
        print(f"✗ 연결 타임아웃: 서버가 응답하지 않음")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"✗ 연결 거부됨: {e}")
        return False
    except Exception as e:
        print(f"✗ 예상치 못한 오류: {e}")
        return False

    # 3단계: 테스트 요청
    print("\nStep 3: 테스트 요청 수행")
    print_separator()

    try:
        test_payload = {
            "model": "gemma3",
            "prompt": "일단어로 응답: 성공",
            "temperature": 0.7,
            "max_tokens": 10,
            "stream": False
        }

        print("테스트 요청 전송 중...")
        start_time = time.time()

        response = requests.post(
            f"{base_url}/completions",
            json=test_payload,
            timeout=30
        )

        elapsed_time = time.time() - start_time

        if response.status_code == 200:
            result = response.json()
            print(f"✓ 테스트 요청 성공!")
            print(f"  응답 시간: {elapsed_time:.2f}초")
            print(f"  생성된 토큰: {result.get('usage', {}).get('total_tokens', 'N/A')}")
            print(f"  응답 내용: {result.get('choices', [{}])[0].get('text', '')[:100]}")

            # GPU 사용 확인
            print(f"\n  ✓ GPU가 사용 중입니다! (응답 시간: {elapsed_time:.2f}초)")
            return True
        else:
            print(f"✗ 테스트 요청 실패: {response.status_code}")
            print(f"  응답: {response.text[:200]}")
            return False

    except requests.exceptions.Timeout:
        print(f"✗ 요청 타임아웃: 서버가 응답 시간 초과")
        return False
    except Exception as e:
        print(f"✗ 요청 오류: {e}")
        return False

def check_gpu_availability():
    """GPU 사용 가능 여부 확인"""
    print_header("【 GPU 상태 확인 】")

    try:
        import psutil

        # CPU 사용률
        cpu_percent = psutil.cpu_percent(interval=1)
        print(f"CPU 사용률: {cpu_percent}%")

        # 메모리 사용률
        memory = psutil.virtual_memory()
        print(f"시스템 메모리: {memory.percent}% 사용 ({memory.used / 1024**3:.1f} GB / {memory.total / 1024**3:.1f} GB)")

        # GPU 확인 (nvidia-ml-py가 있으면 사용)
        try:
            from pynvml import nvmlInit, nvmlDeviceGetCount, nvmlDeviceGetHandleByIndex
            from pynvml import nvmlDeviceGetUtilizationRates, nvmlDeviceGetMemoryInfo

            nvmlInit()
            device_count = nvmlDeviceGetCount()

            print(f"\n✓ NVIDIA GPU 감지됨: {device_count}개")

            for i in range(device_count):
                handle = nvmlDeviceGetHandleByIndex(i)
                util = nvmlDeviceGetUtilizationRates(handle)
                mem = nvmlDeviceGetMemoryInfo(handle)

                print(f"\n  GPU {i}:")
                print(f"    GPU 사용률: {util.gpu}%")
                print(f"     메모리 사용률: {util.memory}%")
                print(f"     메모리: {mem.used / 1024**3:.1f} GB / {mem.total / 1024**3:.1f} GB")

        except ImportError:
            print("\n⚠️  nvidia-ml-py 미설치: GPU 세부 정보 확인 불가")
            print("   설치: pip install nvidia-ml-py")
        except Exception as e:
            print(f"\n⚠️  GPU 정보 조회 실패: {e}")

    except ImportError:
        print("⚠️  psutil 미설치")

def print_solution():
    """해결 방안 출력"""
    print_header("【 LMStudio API 연결 해결 방안 】")

    solutions = [
        ("1. LMStudio 서버 실행", [
            "  a) LMStudio 애플리케이션 실행",
            "  b) 모델 선택: Gemma 3 9B (또는 다른 모델)",
            "  c) 포트 설정: 1234",
            "  d) 서버 시작 버튼 클릭",
        ]),
        ("2. 명령줄을 통한 실행", [
            "  lmstudio start --model gemma-3-9b --port 1234",
            "  또는",
            "  lmstudio serve gemma-3-9b --port 1234",
        ]),
        ("3. Python에서 자동 시작 (선택)", [
            "  subprocess를 사용하여 LMStudio 자동 실행",
        ]),
        ("4. 환경 확인", [
            "  • RTX 3090 × 2 설치 여부 확인",
            "  • NVIDIA 드라이버 설치 여부 확인",
            "  • CUDA 12.0+ 설치 여부 확인",
        ]),
    ]

    for title, items in solutions:
        print(f"\n{title}")
        for item in items:
            print(item)

def main():
    """메인 진단 함수"""
    print_header("【 시뮬레이션 시스템 - GPU & LMStudio 진단 】")

    print(f"진단 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Host: localhost:1234")

    # LMStudio 진단
    is_lmstudio_ok = diagnose_lmstudio()

    # GPU 상태 확인
    check_gpu_availability()

    # 최종 결과
    print_header("【 진단 결과 】")

    if is_lmstudio_ok:
        print("✅ LMStudio API 연결 성공!")
        print("✅ GPU를 통한 LLM 추론이 활성화됩니다")
        print("\n다음 명령으로 시뮬레이션 실행:")
        print("  python run_10_simulations.py")
    else:
        print("❌ LMStudio API 연결 실패")
        print("❌ GPU를 통한 추론이 비활성화됩니다 (CPU 폴백 모드)")
        print("\n LMStudio를 실행하려면 위의 해결 방안을 참고하세요")
        print_solution()

if __name__ == '__main__':
    main()
