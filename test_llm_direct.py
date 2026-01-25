#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LMStudio LLM 직접 호출 테스트
"""

import sys
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from infrastructure.llm_client import get_llm_client
import time

def test_direct_llm_call():
    """LLM 직접 호출 테스트"""
    print("=" * 100)
    print("【 LMStudio LLM 직접 호출 테스트 】")
    print("=" * 100 + "\n")

    # 클라이언트 생성
    print("Step 1: LLM 클라이언트 초기화...")
    client = get_llm_client()
    print(f"  ✓ 클라이언트 생성 완료")
    print(f"  연결 상태: {client.is_connected}\n")

    # 테스트 1: 간단한 완성 요청
    print("Step 2: 간단한 완성 요청...")
    print("-" * 100)

    prompt = "한 문장으로: 인공지능이란"
    print(f"프롬프트: {prompt}\n")

    start_time = time.time()
    response = client.complete(prompt, max_tokens=50)
    elapsed_time = time.time() - start_time

    print(f"응답 시간: {elapsed_time:.2f}초")
    print(f"상태: {response.get('status')}")
    print(f"텍스트: {response.get('text')[:100]}")
    print(f"토큰: {response.get('tokens')}\n")

    # 테스트 2: JSON 생성 요청
    print("Step 3: JSON 생성 요청...")
    print("-" * 100)

    json_prompt = """다음 항목에 대해 JSON으로 응답하세요:
    - 이름: 홍길동
    - 나이: 30
    - 직업: 개발자"""

    print(f"프롬프트: {json_prompt}\n")

    start_time = time.time()
    response = client.generate_json(json_prompt, max_tokens=100)
    elapsed_time = time.time() - start_time

    print(f"응답 시간: {elapsed_time:.2f}초")
    print(f"상태: {response.get('status')}")
    if response.get('data'):
        import json
        print(f"데이터: {json.dumps(response.get('data'), indent=2, ensure_ascii=False)}")
    print(f"토큰: {response.get('tokens')}\n")

    # 테스트 3: 에이전트 호출
    print("Step 4: LLM Agent 호출...")
    print("-" * 100)

    try:
        from agents.llm_agents import EntityLifeStoryGenerator
        from agents.base_agent import AgentTask

        agent = EntityLifeStoryGenerator()
        print(f"✓ Agent 초기화: {agent.agent_name}\n")

        # 더미 태스크
        task = AgentTask(
            task_id="test_001",
            task_type="generate_life_story",
            input={
                'entity_profile': {
                    'id': 'entity_001',
                    'name': '테스트 엔티티',
                    'age': 30,
                    'gender': '남성',
                    'occupation': '상인',
                    'personality_traits': ['용감함', '영리함']
                },
                'time_span': {'from': 0, 'to': 1}
            },
            context={
                'world_context': {
                    'year': 1900,
                    'location': '서울',
                    'social_tension': 0.5,
                    'economic_status': 'normal'
                }
            }
        )

        print("태스크 생성 완료")
        print("Agent 실행 중...\n")

        start_time = time.time()
        result = agent.execute(task)
        elapsed_time = time.time() - start_time

        print(f"실행 시간: {elapsed_time:.2f}초")
        print(f"결과 키: {list(result.keys())}")
        if 'error' not in result:
            print(f"Entity ID: {result.get('entity_id')}")
            print(f"내러티브: {result.get('narrative', '')[:100]}")
            print(f"주요 이벤트: {result.get('key_events')[:2]}")
            print("\n✓ Agent 실행 성공!")
        else:
            print(f"✗ Agent 오류: {result.get('error')}")

    except Exception as e:
        print(f"✗ Agent 호출 오류: {e}")
        import traceback
        traceback.print_exc()

    # 최종 통계
    print("\n" + "=" * 100)
    print("【 LLM 통계 】")
    print("=" * 100)
    stats = client.get_stats()
    print(f"총 호출 수: {stats['calls']}")
    print(f"총 토큰: {stats['total_tokens']}")
    print(f"평균 토큰/호출: {stats['avg_tokens_per_call']:.0f}")
    print(f"모델: {stats['model']}")
    print(f"엔드포인트: {stats['endpoint']}")

if __name__ == '__main__':
    test_direct_llm_call()
