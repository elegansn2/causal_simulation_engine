"""
개선된 JSON 파싱 테스트
"""

from agents.llm_agents import EntityLifeStoryGenerator, CharacterPsychologySimulator
from agents.base_agent import AgentTask
from entities.entity import Entity, Personality
from infrastructure.llm_client_pool import get_llm_pool
import time

def safe_print(text: str) -> None:
    """UTF-8 인코딩 오류 방지 출력"""
    try:
        print(text)
    except UnicodeEncodeError:
        encoded = text.encode('ascii', errors='replace').decode('ascii')
        print(encoded)
    except Exception:
        pass

def test_improved_parsing():
    safe_print("="*80)
    safe_print("개선된 JSON 파싱 테스트 시작")
    safe_print("="*80)

    # Pool 초기화 확인
    pool = get_llm_pool()
    safe_print(f"\n사용 가능한 모델: {len(pool.get_available_clients())}개")

    # 테스트 엔티티 생성
    test_entity = Entity(
        id="test_001",
        name="김철수",
        birth_year=1870,
        gender="male",
        ethnicity="한국인",
        importance="S",
        personality=Personality(
            traits=["교활함", "냉정함"],
            values=["부", "명예"],
            fears=["질병"],
            desires=["성공"]
        )
    )

    # 1. EntityLifeStoryGenerator 테스트
    safe_print("\n" + "="*80)
    safe_print("TEST 1: EntityLifeStoryGenerator")
    safe_print("="*80)

    life_story_gen = EntityLifeStoryGenerator()
    task1 = AgentTask(
        task_id="test_life_story",
        task_type="entity_life_story",
        input={
            'entity_profile': {
                'id': test_entity.id,
                'name': test_entity.name,
                'personality': {
                    'traits': test_entity.personality.traits,
                    'values': test_entity.personality.values
                }
            },
            'time_span': {'from': 0, 'to': 1}
        },
        context={
            'world_context': {
                'year': 1900,
                'location': '서울',
                'social_tension': 0.7
            }
        }
    )

    start = time.time()
    result1 = life_story_gen.execute(task1)
    elapsed = time.time() - start

    safe_print(f"\n실행 시간: {elapsed:.2f}초")
    safe_print(f"결과 키: {list(result1.keys())}")

    if 'error' not in result1:
        safe_print("[OK] JSON 파싱 성공!")
        safe_print(f"  narrative: {result1.get('narrative', '')[:100]}...")
        safe_print(f"  key_events: {len(result1.get('key_events', []))}개")
        safe_print(f"  decisions_made: {len(result1.get('decisions_made', []))}개")
    else:
        safe_print(f"[ERROR] 실패: {result1.get('error')}")

    # 2. CharacterPsychologySimulator 테스트
    safe_print("\n" + "="*80)
    safe_print("TEST 2: CharacterPsychologySimulator")
    safe_print("="*80)

    psych_sim = CharacterPsychologySimulator()
    task2 = AgentTask(
        task_id="test_psychology",
        task_type="character_psychology",
        input={
            'entity_id': test_entity.id,
            'personality_profile': {
                'traits': test_entity.personality.traits,
                'values': test_entity.personality.values
            },
            'current_emotional_state': {
                'primary_emotion': 'neutral',
                'intensity': 0.5
            },
            'recent_experiences': []
        },
        context={'world_context': {}}
    )

    start = time.time()
    result2 = psych_sim.execute(task2)
    elapsed = time.time() - start

    safe_print(f"\n실행 시간: {elapsed:.2f}초")
    safe_print(f"결과 키: {list(result2.keys())}")

    if 'error' not in result2:
        safe_print("[OK] JSON 파싱 성공!")
        safe_print(f"  psychological_state: {list(result2.get('psychological_state', {}).keys())}")
        safe_print(f"  decision: {list(result2.get('decision', {}).keys())}")
    else:
        safe_print(f"[ERROR] 실패: {result2.get('error')}")

    # 통계
    safe_print("\n" + "="*80)
    safe_print("LLM Pool 통계")
    safe_print("="*80)
    stats = pool.get_stats()
    safe_print(f"총 호출: {stats['total_calls']}")
    safe_print(f"성공: {stats['successful_calls']}")
    safe_print(f"실패: {stats['failed_calls']}")
    safe_print(f"Fallback: {stats['fallback_calls']}")
    safe_print(f"\n모델별 사용:")
    for model, count in stats['model_usage'].items():
        safe_print(f"  {model}: {count}회")

    safe_print("\n" + "="*80)
    safe_print("테스트 완료")
    safe_print("="*80)

if __name__ == '__main__':
    test_improved_parsing()
