"""
LLM 응답 형식 테스트
"""

from infrastructure.llm_client_pool import get_llm_pool
import json
import re

def safe_print(text: str) -> None:
    """UTF-8 인코딩 오류 방지 출력"""
    try:
        print(text)
    except UnicodeEncodeError:
        encoded = text.encode('ascii', errors='replace').decode('ascii')
        print(encoded)
    except Exception:
        pass

def test_llm_response():
    pool = get_llm_pool()

    # 실제 시뮬레이션과 동일한 프롬프트 테스트
    prompt = """당신은 역사적 인물의 생애를 기록하는 전기 작가입니다.

[인물 프로필]
이름: 김철수
나이: 30세
성격: 교활함, 냉정함
가치관: 부, 명예

[시대 배경]
연도: 1900년
장소: 서울

이 인물의 생애를 객관적으로 기록하세요.

**중요: 응답은 반드시 순수한 JSON 형식으로만 작성하세요. 마크다운 코드 블록(```json)을 사용하지 말고, 다른 설명 없이 JSON만 출력하세요.**

형식:
{
    "narrative": "객관적 사실 중심의 전기 서술",
    "key_events": ["사건1", "사건2"],
    "internal_changes": {"성향": "변화"},
    "external_changes": {"직업": "변화", "거주지": "변화"},
    "decisions_made": ["결정1"],
    "seeds_for_future": ["미래 사건1"]
}"""

    safe_print("프롬프트 전송 중...")
    safe_print("="*80)

    response = pool.complete(prompt, max_tokens=512, retry_on_fail=False)

    safe_print(f"Status: {response['status']}")
    safe_print(f"Model: {response.get('model', 'unknown')}")
    safe_print(f"\n원본 응답:")
    safe_print("="*80)
    raw_text = response.get('text', '')
    safe_print(raw_text)
    safe_print("="*80)

    # 개선된 JSON 파싱
    text = raw_text.strip()

    # 마크다운 코드 블록 제거
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*$', '', text)
    text = text.strip()

    safe_print(f"\n전처리 후:")
    safe_print("="*80)
    safe_print(text)
    safe_print("="*80)

    # JSON 추출
    if '{' in text:
        json_start = text.index('{')
        json_text = text[json_start:]
        json_end = json_text.rfind('}') + 1
        json_str = json_text[:json_end]

        safe_print(f"\n추출된 JSON:")
        safe_print("="*80)
        safe_print(json_str)
        safe_print("="*80)

        try:
            data = json.loads(json_str)
            safe_print(f"\n[OK] JSON 파싱 성공!")
            safe_print(json.dumps(data, indent=2, ensure_ascii=False))
        except json.JSONDecodeError as e:
            safe_print(f"\n[ERROR] JSON 파싱 실패: {e}")
            safe_print(f"위치: {e.pos}")
            safe_print(f"문제 부분: ...{json_str[max(0,e.pos-50):e.pos+50]}...")

if __name__ == '__main__':
    test_llm_response()
