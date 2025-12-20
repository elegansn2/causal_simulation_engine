#!/usr/bin/env python3
"""
5 Turn 테스트 스크립트
모든 개선사항을 포함한 테스트
"""

import sys
import logging
from pathlib import Path
from datetime import datetime

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(name)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 프로젝트 경로 추가
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from core.initialization import SimulationInitializer
from core.turn_orchestrator import TurnOrchestrator
from infrastructure.disk_io_manager import DiskIOManager
from infrastructure.protagonist_narrator import ProtagonistNarrator


def run_5turn_test():
    """5 Turn 테스트 실행"""
    logger.info("=" * 80)
    logger.info("5 TURN 테스트 시작")
    logger.info("=" * 80)

    # 시뮬레이션 디렉토리 생성
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sim_dir = project_root / "simulations" / f"test_5turns_{timestamp}"
    sim_dir.mkdir(parents=True, exist_ok=True)

    logger.info(f"시뮬레이션 디렉토리: {sim_dir}")

    # 사용자 설정
    user_config = {
        'start_year': 1900,
        'end_year': 1901,
        'initial_population': 50,  # 50명으로 축소
        'target_population': 100,
        'location_description': '한양 마을',
        'cultural_context': '조선 근대 전환기',
        'protagonist_name': '이준호',
        'protagonist_birth_year': 1880,
        'protagonist_gender': 'male',
        'protagonist_occupation': '양반',
        'protagonist_background': '몰락한 양반가',
        'turns_per_year': 4,
        'max_turns': 5,  # 정확히 5턴만
        'create_genealogy': True
    }

    try:
        # ============ PHASE 1: 초기화 ============
        logger.info("\n[PHASE 1] 시뮬레이션 초기화 중...")
        initializer = SimulationInitializer(sim_dir)
        init_data = initializer.initialize_from_user_input(user_config)

        logger.info(f"✓ Entity 생성: {len(init_data['entities'])}명")

        # Entity 이름 확인
        logger.info("\n생성된 Entity 목록 (처음 10명):")
        for i, (eid, entity) in enumerate(list(init_data['entities'].items())[:10]):
            state = entity.state_history.get(0, {})
            if hasattr(state, 'wealth'):
                wealth = state.wealth
            else:
                wealth = state.get('wealth', 0) if isinstance(state, dict) else 0
            logger.info(f"  {i+1}. {entity.name} ({entity.importance.value}) - "
                       f"wealth: {wealth:.2f}, status: {state.get('social_status', 0) if isinstance(state, dict) else getattr(state, 'social_status', 0):.2f}")

        # ============ PHASE 2: 시뮬레이션 실행 ============
        logger.info("\n[PHASE 2] 시뮬레이션 실행 중 (5 TURNS)...")
        disk_io = DiskIOManager(sim_dir)
        orchestrator = TurnOrchestrator(init_data['config'], disk_io)
        orchestrator.initialize_simulation(
            init_data['entities'],
            init_data['world_state']
        )

        snapshots = orchestrator.run_simulation(max_turns=5)

        logger.info(f"\n✓ {len(snapshots)} Turn 완료")

        # ============ PHASE 3: 결과 검증 ============
        logger.info("\n[PHASE 3] 결과 검증 중...")

        # 저장된 파일 확인
        turns_dir = sim_dir / "turns"
        saved_turns = list(turns_dir.glob("turn_*.json"))
        logger.info(f"✓ 저장된 Turn 파일: {len(saved_turns)}개")

        entities_dir = sim_dir / "entities"
        saved_entities = list(entities_dir.rglob("*.json"))
        logger.info(f"✓ 저장된 Entity 파일: {len(saved_entities)}개")

        # ============ PHASE 4: 주인공 Life Story 출력 ============
        logger.info("\n[PHASE 4] 주인공 정보 출력 중...")
        protagonist = None
        for entity in init_data['entities'].values():
            if entity.name == user_config['protagonist_name']:
                protagonist = entity
                break

        if protagonist:
            logger.info("\n" + "=" * 80)
            logger.info("주인공 프로필 & 생애사")
            logger.info("=" * 80)

            # 기본 정보
            logger.info(f"\n【 기본 정보 】")
            logger.info(f"이름: {protagonist.name}")
            logger.info(f"출생연도: {protagonist.birth_year}")
            logger.info(f"성별: {protagonist.gender}")
            logger.info(f"중요도: {protagonist.importance.value}")
            logger.info(f"배경: {user_config.get('protagonist_background', 'N/A')}")

            # 성격
            logger.info(f"\n【 성격 & 가치관 】")
            logger.info(f"  특성: {', '.join(protagonist.personality.traits)}")
            logger.info(f"  가치관: {', '.join(protagonist.personality.values)}")
            logger.info(f"  공포: {', '.join(protagonist.personality.fears)}")
            logger.info(f"  욕망: {', '.join(protagonist.personality.desires)}")

            # 상태 변화 추적
            logger.info(f"\n【 생애 상태 변화 】")
            state_history_keys = sorted([k for k in protagonist.state_history.keys() if isinstance(k, int)])

            if state_history_keys:
                # 초기 상태
                if 0 in state_history_keys:
                    state = protagonist.state_history[0]
                    logger.info(f"\nTurn 0 (1900년 출발):")
                    logger.info(f"  건강: {state.health:.2f}")
                    logger.info(f"  재산: {state.wealth:.2f}")
                    logger.info(f"  사회적 지위: {state.social_status:.2f}")
                    logger.info(f"  직업: {state.occupation}")
                    logger.info(f"  감정: {state.emotional_state}")

                # 변화 추적
                if len(state_history_keys) > 1:
                    logger.info(f"\n상태 변화 기록:")
                    for turn in state_history_keys[1:]:
                        if turn in protagonist.state_history:
                            state = protagonist.state_history[turn]
                            year = user_config['start_year'] + (turn // user_config.get('turns_per_year', 4))
                            logger.info(f"  Turn {turn} ({year}년): 건강={state.health:.2f}, 재산={state.wealth:.2f}, 지위={state.social_status:.2f}")

            # 생애 이벤트
            logger.info(f"\n【 생애 이벤트 】")
            if protagonist.life_events:
                logger.info(f"총 {len(protagonist.life_events)}개의 이벤트 기록:")
                for i, event in enumerate(protagonist.life_events[:10], 1):
                    logger.info(f"  {i}. {event}")
                if len(protagonist.life_events) > 10:
                    logger.info(f"  ... 외 {len(protagonist.life_events) - 10}개")
            else:
                logger.info("(아직 기록된 이벤트 없음)")

            # 생애사 파일 저장
            logger.info("\n【 생애사 파일 저장 중... 】")
            narrator = ProtagonistNarrator(protagonist, user_config)
            output_dir = sim_dir / "protagonist"
            narrative_file = narrator.save_narrative(output_dir)
            logger.info(f"✓ 생애사 저장 완료: {narrative_file}")

            logger.info("\n" + "=" * 80)

        # ============ PHASE 5: 통계 ============
        logger.info("\n[PHASE 5] 시뮬레이션 통계")
        stats = orchestrator.get_statistics()
        logger.info(f"실행된 Turn: {stats['turns_executed']}")
        logger.info(f"현재 연도: {stats['current_year']}")
        logger.info(f"전체 Entity: {stats['total_entities']}")
        logger.info(f"살아있는 Entity: {stats['living_entities']}")
        logger.info(f"총 이벤트: {stats['total_events']}")
        logger.info(f"메모리 사용: {stats['memory_usage_mb']:.2f} MB")

        logger.info("\n" + "=" * 80)
        logger.info("✓ 5 TURN 테스트 완료")
        logger.info("=" * 80)
        logger.info(f"결과 위치: {sim_dir}")

        return True

    except Exception as e:
        logger.error(f"❌ 테스트 실패: {e}", exc_info=True)
        return False


if __name__ == "__main__":
    success = run_5turn_test()
    sys.exit(0 if success else 1)
