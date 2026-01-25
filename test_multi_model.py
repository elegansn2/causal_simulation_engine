"""
멀티 모델 연결 테스트
gemma-3-27b + gpt-oss-20b (LMStudio) + gpt-oss:20b (Ollama)
"""

import sys
from infrastructure.llm_client_pool import get_llm_pool

def main():
    print("=" * 80)
    print("Multi-Model Connection Test")
    print("=" * 80)
    print()

    # LLM Pool 초기화
    pool = get_llm_pool()

    # 연결된 모델 확인
    available = pool.get_available_clients()

    print(f"Available Models: {len(available)}")
    print("-" * 80)

    for model_name in available:
        client = pool.clients[model_name]
        status = "OK" if client.is_connected else "FAIL"
        print(f"  [{status}] {model_name}")
        print(f"       URL: {client.config.base_url}")
        print(f"       Model: {client.config.model}")
        print()

    if not available:
        print("ERROR: No models available!")
        return False

    # 간단한 테스트 프롬프트
    print("=" * 80)
    print("Testing Each Model")
    print("=" * 80)
    print()

    test_prompt = "Say 'Hello' in one word."

    for model_name in available:
        print(f"Testing {model_name}...")
        response = pool.complete(test_prompt, prefer_model=model_name)

        if response['status'] == 'success':
            print(f"  Response: {response['text'][:50]}")
            print(f"  Tokens: {response['tokens']}")
        else:
            print(f"  Status: {response['status']}")
        print()

    # 통계
    print("=" * 80)
    print("Statistics")
    print("=" * 80)
    stats = pool.get_stats()
    print(f"Total Calls: {stats['total_calls']}")
    print(f"Successful: {stats['successful_calls']}")
    print(f"Success Rate: {stats['success_rate']:.1%}")
    print()

    print("Model Usage:")
    for model, count in stats['model_usage'].items():
        print(f"  {model}: {count} calls")
    print()

    pool.shutdown()

    print("[OK] All tests completed!")
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
