"""
LMStudio 연결 테스트용 짧은 시뮬레이션
5 Turn만 실행하여 LLM 생성 확인
"""

import sys
import io
import logging
from pathlib import Path
from datetime import datetime

# UTF-8 인코딩 설정
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('test_llm_simulation.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

from core.initialization import SimulationInitializer
from core.turn_orchestrator import TurnOrchestrator
from infrastructure.disk_io_manager import DiskIOManager
from infrastructure.llm_client import get_llm_client

def main():
    print("=" * 80)
    print("LMStudio 연결 테스트 시뮬레이션 (5 Turns)")
    print("=" * 80)
    print()

    # LMStudio 연결 확인
    client = get_llm_client()
    print(f"LMStudio 연결 상태: {'✅ 연결됨' if client.is_connected else '❌ 연결 안 됨'}")
    print(f"모델: {client.config.model}")
    print(f"서버: {client.config.base_url}")
    print()

    # 시뮬레이션 디렉토리 생성
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sim_dir = Path(f"./simulations/llm_test_{timestamp}")
    sim_dir.mkdir(parents=True, exist_ok=True)

    print(f"시뮬레이션 디렉토리: {sim_dir}")
    print()

    # 초기화
    print("시뮬레이션 초기화 중...")
    initializer = SimulationInitializer(sim_dir)

    user_config = {
        'start_year': 1900,
        'end_year': 1910,
        'initial_population': 50,  # 적은 인구로 시작
        'target_population': 100,
        'location_description': '작은 마을',
        'cultural_context': '근대 전환기',
        'protagonist_name': '김철수',
        'protagonist_birth_year': 1880,  # 시뮬레이션 기간 내
        'protagonist_gender': 'male',
        'protagonist_background': '평민',
        'turns_per_year': 2  # 연간 2 턴 (빠른 테스트)
    }

    init_data = initializer.initialize_from_user_input(user_config)

    print(f"✅ 초기화 완료: {len(init_data['entities'])}개 Entity 생성")
    print()

    # 시뮬레이션 실행
    disk_io = DiskIOManager(sim_dir)
    orchestrator = TurnOrchestrator(init_data['config'], disk_io)
    orchestrator.initialize_simulation(
        init_data['entities'],
        init_data['world_state']
    )

    print("=" * 80)
    print("시뮬레이션 실행 시작 (5 Turns)")
    print("=" * 80)
    print()

    try:
        snapshots = orchestrator.run_simulation(max_turns=5)

        print()
        print("=" * 80)
        print("시뮬레이션 완료!")
        print("=" * 80)

        # 최종 통계
        stats = orchestrator.get_statistics()

        print()
        print("📊 실행 통계")
        print("-" * 80)
        print(f"총 Turn 수: {stats['turns_executed']}")
        print(f"최종 연도: {stats['current_year']}")
        print(f"총 Entity 수: {stats['total_entities']}")
        print(f"생존 Entity: {stats['living_entities']}")
        print(f"총 이벤트: {stats['total_events']}")
        print(f"메모리 사용: {stats['memory_usage_mb']:.2f} MB")
        print(f"디스크 사용: {stats['disk_stats']['total_size_mb']:.2f} MB")
        print()

        # LLM 통계
        client.log_stats()
        print()

        print(f"💾 저장 위치: {sim_dir}")
        print()

        # 샘플 이벤트 출력
        if snapshots:
            last_snapshot = snapshots[-1]
            print("📝 마지막 Turn 이벤트 샘플 (최대 3개):")
            print("-" * 80)
            for i, event in enumerate(last_snapshot.events[:3]):
                print(f"{i+1}. {event.description[:100]}")
            print()

        return True

    except Exception as e:
        logger.error(f"시뮬레이션 실패: {e}", exc_info=True)
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
