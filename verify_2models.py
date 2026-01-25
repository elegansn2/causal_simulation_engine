"""
2개 모델 설정 검증
"""

from infrastructure.llm_client_pool import get_llm_pool

def safe_print(text: str) -> None:
    try:
        print(text)
    except UnicodeEncodeError:
        encoded = text.encode('ascii', errors='replace').decode('ascii')
        print(encoded)
    except Exception:
        pass

# Pool 재생성
pool = get_llm_pool(force_recreate=True)

safe_print("="*80)
safe_print("모델 설정 검증")
safe_print("="*80)

# 간단한 프롬프트로 여러 번 호출
test_prompt = "간단히 JSON으로 답변: {\"status\": \"ok\"}"

safe_print(f"\n테스트 프롬프트를 10회 전송...\n")

for i in range(10):
    response = pool.complete(test_prompt, max_tokens=50, retry_on_fail=False)
    if response['status'] == 'success':
        safe_print(f"  [{i+1}] 성공")
    else:
        safe_print(f"  [{i+1}] 실패: {response.get('message')}")

# 통계 확인
safe_print("\n" + "="*80)
safe_print("사용 통계")
safe_print("="*80)

stats = pool.get_stats()
safe_print(f"\n총 호출: {stats['total_calls']}")
safe_print(f"성공: {stats['successful_calls']}")
safe_print(f"실패: {stats['failed_calls']}")

safe_print(f"\n모델별 사용:")
for model, count in stats['model_usage'].items():
    pct = (count / stats['total_calls'] * 100) if stats['total_calls'] > 0 else 0
    safe_print(f"  {model}: {count}회 ({pct:.1f}%)")

safe_print("\n" + "="*80)
if len(stats['model_usage']) == 2:
    safe_print("[OK] 2개 모델만 사용됨 - 설정 정상")
else:
    safe_print(f"[ERROR] {len(stats['model_usage'])}개 모델 사용됨 - 설정 확인 필요")
safe_print("="*80)
