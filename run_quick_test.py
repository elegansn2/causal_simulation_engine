"""
빠른 상태 업데이트 테스트 (2턴)
"""

import sys
import os
import time

# 윈도우 프로세스 우선순위 낮춤 (UI 응답성 향상)
if sys.platform == 'win32':
    try:
        import psutil
        p = psutil.Process(os.getpid())
        p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except:
        pass  # psutil 없으면 무시

from infrastructure.llm_client_pool import get_llm_pool
from core.initialization import SimulationInitializer
from core.turn_orchestrator import TurnOrchestrator

def safe_print(text: str) -> None:
    try:
        print(text)
    except UnicodeEncodeError:
        encoded = text.encode('ascii', errors='replace').decode('ascii')
        print(encoded)
    except Exception:
        pass

def main():
    safe_print("="*80)
    safe_print("개선된 상태 업데이트 테스트 (2턴)")
    safe_print("="*80)

    # LLM Pool 초기화
    pool = get_llm_pool()
    available = pool.get_available_clients()
    safe_print(f"\n사용 가능한 모델: {len(available)}개")
    for client_name in available:
        safe_print(f"  - {client_name}")

    # 시뮬레이션 설정
    user_config = {
        'start_year': 1900,
        'end_year': 1905,
        'initial_population': 50,
        'turns_per_year': 2
    }

    safe_print(f"\n설정:")
    safe_print(f"  기간: {user_config['start_year']} - {user_config['end_year']}")
    safe_print(f"  인구: {user_config['initial_population']}명")
    safe_print(f"  턴/년: {user_config['turns_per_year']}")

    # 초기화
    from pathlib import Path
    from infrastructure.disk_io_manager import DiskIOManager
    import tempfile

    sim_dir = Path(tempfile.gettempdir()) / 'quick_test'
    sim_dir.mkdir(exist_ok=True, parents=True)

    initializer = SimulationInitializer(sim_dir)
    init_data = initializer.initialize_from_user_input(user_config)

    disk_io = DiskIOManager(sim_dir)
    orchestrator = TurnOrchestrator(init_data['config'], disk_io)
    orchestrator.initialize_simulation(
        init_data['entities'],
        init_data['world_state']
    )

    safe_print(f"\n엔티티 수: {len(orchestrator.entities)}")

    # S-Rank 엔티티 확인
    s_rank = [e for e in orchestrator.entities.values() if e.importance == 'S']
    safe_print(f"S-Rank 엔티티: {len(s_rank)}명")

    # 2턴 실행
    start_time = time.time()
    safe_print(f"\n{'='*80}")
    safe_print("2턴 시뮬레이션 시작...")
    safe_print(f"{'='*80}\n")

    for i in range(2):
        turn_start = time.time()
        orchestrator.execute_turn()
        turn_elapsed = time.time() - turn_start
        safe_print(f"\nTurn {i} 완료 ({turn_elapsed:.1f}초)")

    total_time = time.time() - start_time

    safe_print(f"\n{'='*80}")
    safe_print(f"시뮬레이션 완료 (총 {total_time:.1f}초)")
    safe_print(f"{'='*80}")

    # 결과 분석: S-Rank 엔티티 2개
    s_entities = [(eid, e) for eid, e in orchestrator.entities.items() if e.importance == 'S'][:2]

    safe_print(f"\n{'='*80}")
    safe_print("상태 변화 분석 (S-Rank 상위 2명)")
    safe_print(f"{'='*80}")

    for idx, (eid, entity) in enumerate(s_entities, 1):
        safe_print(f"\n[{idx}] {entity.name} ({entity.gender}, {1900-entity.birth_year}세)")
        safe_print("-"*80)

        # 성격
        safe_print(f"성격: {', '.join(entity.personality.traits[:3])}")
        safe_print(f"가치관: {', '.join(entity.personality.values)}")

        # 상태 히스토리
        safe_print(f"\n상태 변화 ({len(entity.state_history)}턴):")
        for turn_num in sorted(entity.state_history.keys()):
            state = entity.state_history[turn_num]
            safe_print(f"  Turn {turn_num}:")
            safe_print(f"    위치: {state.location}")
            safe_print(f"    직업: {state.occupation if state.occupation else '없음'}")
            safe_print(f"    나이: {state.age if state.age else '?'}세")

            if state.current_goals:
                safe_print(f"    목표: {state.current_goals[0][:40]}...")

            if state.active_conflicts:
                safe_print(f"    갈등: {state.active_conflicts[0][:40]}...")

        # Life Events
        safe_print(f"\nLife Events ({len(entity.life_events)}개):")
        for event in entity.life_events[:5]:
            safe_print(f"  [{event['year']}] {event['description'][:60]}...")

    # 통계
    safe_print(f"\n{'='*80}")
    safe_print("LLM 통계")
    safe_print(f"{'='*80}")

    stats = pool.get_stats()
    safe_print(f"총 호출: {stats['total_calls']}")
    safe_print(f"성공: {stats['successful_calls']}")
    safe_print(f"실패: {stats['failed_calls']}")
    safe_print(f"Fallback: {stats['fallback_calls']}")

    if stats['total_calls'] > 0:
        success_rate = (stats['successful_calls'] / stats['total_calls']) * 100
        fallback_rate = (stats['fallback_calls'] / stats['total_calls']) * 100
        safe_print(f"\n성공률: {success_rate:.1f}%")
        safe_print(f"Fallback 비율: {fallback_rate:.1f}%")

    safe_print(f"\n모델별 사용:")
    for model, count in stats['model_usage'].items():
        if stats['total_calls'] > 0:
            pct = (count / stats['total_calls']) * 100
            safe_print(f"  {model}: {count}회 ({pct:.1f}%)")

    safe_print(f"\n{'='*80}")
    safe_print("테스트 완료!")
    safe_print(f"{'='*80}")

if __name__ == '__main__':
    main()
