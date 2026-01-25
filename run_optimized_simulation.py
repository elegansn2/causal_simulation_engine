"""
최적화된 10 Turn 시뮬레이션 실행
Qwen3 모델 사용으로 빠른 처리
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
        logging.FileHandler('simulation_optimized.log', encoding='utf-8'),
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
    print("최적화된 시뮬레이션 실행 (Qwen3 모델 기반)")
    print("=" * 80)
    print()

    # LMStudio 연결 확인
    client = get_llm_client()
    print(f"모델: {client.config.model}")
    print(f"연결: {'✓' if client.is_connected else '✗'}")
    print()

    # 시뮬레이션 디렉토리 생성
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sim_dir = Path(f"./simulations/optimized_run_{timestamp}")
    sim_dir.mkdir(parents=True, exist_ok=True)

    print(f"시뮬레이션 디렉토리: {sim_dir.name}")
    print()

    # 초기화
    print("시뮬레이션 초기화 중...")
    initializer = SimulationInitializer(sim_dir)

    user_config = {
        'start_year': 1900,
        'end_year': 1910,
        'initial_population': 50,
        'target_population': 200,
        'location_description': '마을',
        'cultural_context': '근대 전환기',
        'protagonist_name': '김철수',
        'protagonist_birth_year': 1880,
        'protagonist_gender': 'male',
        'protagonist_background': '평민',
        'turns_per_year': 2
    }

    init_data = initializer.initialize_from_user_input(user_config)
    print(f"✓ {len(init_data['entities'])}개 Entity 생성")
    print()

    # 시뮬레이션 실행
    disk_io = DiskIOManager(sim_dir)
    orchestrator = TurnOrchestrator(init_data['config'], disk_io)
    orchestrator.initialize_simulation(
        init_data['entities'],
        init_data['world_state']
    )

    print("=" * 80)
    print("시뮬레이션 실행 시작 (10 Turns)")
    print("=" * 80)
    print()

    try:
        snapshots = orchestrator.run_simulation(max_turns=10)

        print()
        print("=" * 80)
        print("시뮬레이션 완료!")
        print("=" * 80)

        # 최종 통계
        stats = orchestrator.get_statistics()

        print()
        print("📊 실행 통계")
        print("-" * 80)
        print(f"Turn: {stats['turns_executed']}")
        print(f"Year: {stats['current_year']}")
        print(f"Entities: {stats['total_entities']}")
        print(f"Living: {stats['living_entities']}")
        print(f"Events: {stats['total_events']}")
        print(f"Memory: {stats['memory_usage_mb']:.2f} MB")
        print()

        print(f"✓ 저장 위치: {sim_dir}")
        print()

        return True

    except Exception as e:
        logger.error(f"시뮬레이션 실패: {e}", exc_info=True)
        print(f"\n❌ 오류: {e}")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
