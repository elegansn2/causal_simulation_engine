#!/usr/bin/env python3
"""
Claude Code Client 테스트 스크립트
"""

import sys
import logging

# 로깅 설정
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_cli_availability():
    """테스트 1: Claude CLI 가용성"""
    print("\n" + "="*60)
    print("테스트 1: Claude CLI 가용성")
    print("="*60)

    from infrastructure.claude_code_client import ClaudeCodeClient
    client = ClaudeCodeClient()

    print(f"연결 상태: {client.is_connected}")
    return client.is_connected

def test_basic_completion(client=None):
    """테스트 2: 기본 completion"""
    print("\n" + "="*60)
    print("테스트 2: 기본 completion")
    print("="*60)

    if client is None:
        from infrastructure.claude_code_client import ClaudeCodeClient
        client = ClaudeCodeClient()

    if not client.is_connected:
        print("Claude CLI 미연결 - 폴백 테스트")

    response = client.complete("Say 'Hello' in exactly 3 words")
    print(f"상태: {response['status']}")
    print(f"응답: {response['text'][:200]}...")
    print(f"토큰(추정): {response['tokens']}")

    return response['status'] in ['success', 'fallback']

def test_json_generation(client=None):
    """테스트 3: JSON 생성"""
    print("\n" + "="*60)
    print("테스트 3: JSON 생성")
    print("="*60)

    if client is None:
        from infrastructure.claude_code_client import ClaudeCodeClient
        client = ClaudeCodeClient()

    response = client.generate_json(
        "Return a JSON object with keys 'name' (string), 'age' (number), and 'active' (boolean)"
    )
    print(f"상태: {response['status']}")
    print(f"데이터: {response.get('data', {})}")

    return response['status'] in ['success', 'fallback']

def test_provider_factory():
    """테스트 4: Provider Factory"""
    print("\n" + "="*60)
    print("테스트 4: Provider Factory")
    print("="*60)

    from infrastructure.llm_provider import create_llm_client, LLMProvider

    # LMStudio client
    print("LMStudio 클라이언트 생성...")
    lm_client = create_llm_client(LLMProvider.LMSTUDIO)
    print(f"  타입: {type(lm_client).__name__}")
    print(f"  연결: {lm_client.is_connected}")

    # Claude Code client
    print("\nClaude Code 클라이언트 생성...")
    claude_client = create_llm_client(LLMProvider.CLAUDE_CODE)
    print(f"  타입: {type(claude_client).__name__}")
    print(f"  연결: {claude_client.is_connected}")

    return True

def test_config_loading():
    """테스트 5: 설정 로딩"""
    print("\n" + "="*60)
    print("테스트 5: 설정 로딩")
    print("="*60)

    from config import get_active_provider, get_claude_code_config, get_llm_config

    provider = get_active_provider()
    print(f"활성 Provider: {provider}")

    claude_config = get_claude_code_config()
    print(f"Claude Code 설정: {claude_config}")

    llm_config = get_llm_config()
    print(f"LMStudio 설정: {llm_config.get('model', 'N/A')}")

    return True

def test_singleton_switch():
    """테스트 6: Singleton Provider 전환"""
    print("\n" + "="*60)
    print("테스트 6: Singleton Provider 전환")
    print("="*60)

    from infrastructure.llm_client import get_llm_client, set_llm_client, reset_llm_client
    from infrastructure.claude_code_client import ClaudeCodeClient

    # 초기화
    reset_llm_client()

    # 기본 클라이언트 (LMStudio)
    client1 = get_llm_client()
    print(f"기본 클라이언트: {type(client1).__name__}")

    # Claude Code로 전환
    claude_client = ClaudeCodeClient()
    set_llm_client(claude_client)

    client2 = get_llm_client()
    print(f"전환 후 클라이언트: {type(client2).__name__}")

    # 원래대로 복구
    reset_llm_client()

    return type(client2).__name__ == 'ClaudeCodeClient'

def main():
    """메인 테스트 실행"""
    print("="*60)
    print("Claude Code Client 테스트 시작")
    print("="*60)

    results = {}

    # 테스트 실행
    try:
        results['cli_available'] = test_cli_availability()
    except Exception as e:
        print(f"테스트 1 실패: {e}")
        results['cli_available'] = False

    try:
        results['basic_completion'] = test_basic_completion()
    except Exception as e:
        print(f"테스트 2 실패: {e}")
        results['basic_completion'] = False

    try:
        results['json_generation'] = test_json_generation()
    except Exception as e:
        print(f"테스트 3 실패: {e}")
        results['json_generation'] = False

    try:
        results['provider_factory'] = test_provider_factory()
    except Exception as e:
        print(f"테스트 4 실패: {e}")
        results['provider_factory'] = False

    try:
        results['config_loading'] = test_config_loading()
    except Exception as e:
        print(f"테스트 5 실패: {e}")
        results['config_loading'] = False

    try:
        results['singleton_switch'] = test_singleton_switch()
    except Exception as e:
        print(f"테스트 6 실패: {e}")
        results['singleton_switch'] = False

    # 결과 요약
    print("\n" + "="*60)
    print("테스트 결과 요약")
    print("="*60)

    for test_name, passed in results.items():
        status = "✅ 통과" if passed else "❌ 실패"
        print(f"  {test_name}: {status}")

    total = len(results)
    passed = sum(results.values())
    print(f"\n총 {total}개 중 {passed}개 통과")

    return all(results.values())

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
