"""
간단한 JSON 파싱 개선 테스트
"""

from infrastructure.llm_client_pool import get_llm_pool
import json
import re

def safe_print(text: str) -> None:
    try:
        print(text)
    except UnicodeEncodeError:
        encoded = text.encode('ascii', errors='replace').decode('ascii')
        print(encoded)
    except Exception:
        pass

def improved_json_parse(text: str) -> dict:
    """개선된 JSON 파싱"""
    # 마크다운 코드 블록 제거
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*$', '', text)
    text = text.strip()

    if '{' in text:
        json_start = text.index('{')
        json_text = text[json_start:]
        json_end = json_text.rfind('}') + 1
        if json_end == 0:
            raise ValueError("JSON closing brace not found")
        json_str = json_text[:json_end]
        return json.loads(json_str)
    else:
        raise ValueError("JSON opening brace not found")

def test_json_parsing():
    pool = get_llm_pool()

    # 개선된 프롬프트 테스트
    prompt = """당신은 역사 기록자입니다.

[인물]
이름: 김철수
성격: 교활함, 냉정함

[상황]
연도: 1900년
장소: 서울

**CRITICAL: 순수한 JSON만 출력하세요. 마크다운 코드 블록을 사용하지 마세요.**

JSON 형식:
{
    "narrative": "1문장 요약",
    "key_events": ["사건1"],
    "internal_changes": {"성향": "변화"},
    "external_changes": {"직업": "변화", "거주지": "변화"},
    "decisions_made": ["결정1"],
    "seeds_for_future": ["사건1"]
}"""

    safe_print("="*80)
    safe_print("개선된 JSON 파싱 테스트")
    safe_print("="*80)

    response = pool.complete(prompt, max_tokens=2048, retry_on_fail=False)

    safe_print(f"\nStatus: {response['status']}")
    safe_print(f"Model: {response.get('model', 'unknown')}")

    raw_text = response.get('text', '')
    safe_print(f"\n원본 응답 ({len(raw_text)} chars):")
    safe_print("="*80)
    safe_print(raw_text[:500])
    if len(raw_text) > 500:
        safe_print(f"... ({len(raw_text)-500} more chars)")
    safe_print("="*80)

    try:
        data = improved_json_parse(raw_text)
        safe_print("\n[SUCCESS] JSON 파싱 성공!")
        safe_print(json.dumps(data, indent=2, ensure_ascii=False))

        # 필드 확인
        safe_print("\n필드 확인:")
        for key in ["narrative", "key_events", "internal_changes", "external_changes", "decisions_made", "seeds_for_future"]:
            if key in data:
                safe_print(f"  [{key}] OK")
            else:
                safe_print(f"  [{key}] MISSING")

    except Exception as e:
        safe_print(f"\n[FAILED] JSON 파싱 실패: {e}")

    # 통계
    stats = pool.get_stats()
    safe_print(f"\n통계:")
    safe_print(f"  총 호출: {stats['total_calls']}")
    safe_print(f"  성공: {stats['successful_calls']}")
    safe_print(f"  실패: {stats['failed_calls']}")

if __name__ == '__main__':
    test_json_parsing()
