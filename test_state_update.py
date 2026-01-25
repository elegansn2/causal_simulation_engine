"""
상태 업데이트 로직 테스트
"""

from run_parallel_demo import main
import json
from pathlib import Path

def safe_print(text: str) -> None:
    try:
        print(text)
    except UnicodeEncodeError:
        encoded = text.encode('ascii', errors='replace').decode('ascii')
        print(encoded)
    except Exception:
        pass

if __name__ == '__main__':
    safe_print("="*80)
    safe_print("상태 업데이트 개선 테스트 (2턴만 실행)")
    safe_print("="*80)

    # 2턴만 실행하는 짧은 테스트
    from core.turn_orchestrator import TurnOrchestrator
    from core.initialization import initialize_simulation_from_user_input
    from infrastructure.llm_client_pool import get_llm_pool

    # 초기화
    pool = get_llm_pool()
    safe_print(f"\nLLM Pool 초기화 완료: {len(pool.get_available_clients())}개 모델")

    user_config = {
        'start_year': 1900,
        'end_year': 1905,
        'initial_population': 50,
        'turns_per_year': 2
    }

    sim_state = initialize_simulation_from_user_input(user_config)
    orchestrator = TurnOrchestrator(sim_state)

    safe_print(f"엔티티 수: {len(orchestrator.entities)}")
    safe_print(f"\n2턴 시뮬레이션 시작...\n")

    # 2턴만 실행
    for i in range(2):
        safe_print(f"\n{'='*80}")
        safe_print(f"Turn {i} 실행 중...")
        safe_print(f"{'='*80}")
        orchestrator.execute_turn()

    safe_print(f"\n{'='*80}")
    safe_print("시뮬레이션 완료 - 결과 분석")
    safe_print(f"{'='*80}")

    # 결과 확인: S-Rank 엔티티 2개의 상태 변화 확인
    s_rank_entities = [(eid, e) for eid, e in orchestrator.entities.items() if e.importance == 'S'][:2]

    for idx, (eid, entity) in enumerate(s_rank_entities, 1):
        safe_print(f"\n엔티티 {idx}: {entity.name}")
        safe_print("-"*80)

        # 상태 히스토리 확인
        safe_print(f"상태 히스토리: {len(entity.state_history)}턴")

        for turn_num in sorted(entity.state_history.keys()):
            state = entity.state_history[turn_num]
            safe_print(f"\nTurn {turn_num}:")
            safe_print(f"  위치: {state.location}")
            safe_print(f"  직업: {state.occupation}")
            safe_print(f"  목표: {state.current_goals}")
            safe_print(f"  갈등: {state.active_conflicts}")
            safe_print(f"  감정: {state.emotional_state}")

        # Life Events 확인
        safe_print(f"\nLife Events: {len(entity.life_events)}개")
        for event in entity.life_events[:3]:
            safe_print(f"  Turn {event['turn']}: {event['description'][:50]}...")

    # LLM 통계
    safe_print(f"\n{'='*80}")
    safe_print("LLM Pool 통계")
    safe_print(f"{'='*80}")
    stats = pool.get_stats()
    safe_print(f"총 호출: {stats['total_calls']}")
    safe_print(f"성공: {stats['successful_calls']}")
    safe_print(f"실패: {stats['failed_calls']}")
    safe_print(f"Fallback: {stats['fallback_calls']}")

    if stats['total_calls'] > 0:
        success_rate = (stats['successful_calls'] / stats['total_calls']) * 100
        safe_print(f"성공률: {success_rate:.1f}%")

    safe_print(f"\n모델별 사용:")
    for model, count in stats['model_usage'].items():
        pct = (count / stats['total_calls'] * 100) if stats['total_calls'] > 0 else 0
        safe_print(f"  {model}: {count}회 ({pct:.1f}%)")

    safe_print(f"\n{'='*80}")
    safe_print("테스트 완료!")
    safe_print(f"{'='*80}")
