"""
멀티 모델 병렬 처리 데모
gemma-3-27b + gpt-oss:20b 동시 활용
"""

import sys
import io
import logging
import os
from pathlib import Path
from datetime import datetime

# 윈도우 프로세스 우선순위 낮춤 (UI 응답성 향상)
if sys.platform == 'win32':
    try:
        import psutil
        p = psutil.Process(os.getpid())
        p.nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except:
        pass  # psutil 없으면 무시

# UTF-8 인코딩 설정
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('simulation_parallel.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

from core.initialization import SimulationInitializer
from core.turn_orchestrator import TurnOrchestrator
from infrastructure.disk_io_manager import DiskIOManager
from infrastructure.llm_client_pool import get_llm_pool


def main():
    print("=" * 80)
    print("Multi-Model Parallel Processing Demo")
    print("=" * 80)
    print()

    # LLM Pool 초기화 확인
    pool = get_llm_pool()
    available = pool.get_available_clients()

    print("LLM Models:")
    print("-" * 80)
    for client_name in available:
        print(f"  [OK] {client_name}")

    if not available:
        print("  [ERROR] No LLM models available!")
        print("  Please start LMStudio (port 1234) or Ollama (port 11434)")
        return False

    print()
    print(f"Available models: {len(available)}")
    print(f"Max parallel workers: 4")
    print()

    # 시뮬레이션 디렉토리 생성
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sim_dir = Path(f"./simulations/parallel_demo_{timestamp}")
    sim_dir.mkdir(parents=True, exist_ok=True)

    print(f"Simulation directory: {sim_dir.name}")
    print()

    # 초기화
    print("Initializing simulation...")
    initializer = SimulationInitializer(sim_dir)

    user_config = {
        'start_year': 1900,
        'end_year': 1905,
        'initial_population': 50,
        'target_population': 200,
        'location_description': 'village',
        'cultural_context': 'modernization period',
        'protagonist_name': 'Kim Chulsoo',
        'protagonist_birth_year': 1880,
        'protagonist_gender': 'male',
        'protagonist_background': 'commoner',
        'turns_per_year': 2
    }

    init_data = initializer.initialize_from_user_input(user_config)
    print(f"[OK] {len(init_data['entities'])} entities created")
    print()

    # 시뮬레이션 실행
    disk_io = DiskIOManager(sim_dir)
    orchestrator = TurnOrchestrator(init_data['config'], disk_io)
    orchestrator.initialize_simulation(
        init_data['entities'],
        init_data['world_state']
    )

    print("=" * 80)
    print("Starting Parallel Simulation (5 Turns)")
    print("=" * 80)
    print()

    try:
        start_time = datetime.now()
        snapshots = orchestrator.run_simulation(max_turns=5)
        end_time = datetime.now()

        print()
        print("=" * 80)
        print("Simulation Complete!")
        print("=" * 80)

        # 실행 시간
        duration = (end_time - start_time).total_seconds()
        print()
        print(f"Execution time: {duration:.1f} seconds ({duration/60:.1f} minutes)")
        print()

        # 최종 통계
        stats = orchestrator.get_statistics()

        print("Execution Statistics")
        print("-" * 80)
        print(f"Turns: {stats['turns_executed']}")
        print(f"Year: {stats['current_year']}")
        print(f"Entities: {stats['total_entities']}")
        print(f"Living: {stats['living_entities']}")
        print(f"Events: {stats['total_events']}")
        print(f"Memory: {stats['memory_usage_mb']:.2f} MB")
        print()

        # LLM Pool 통계
        pool_stats = pool.get_stats()
        print("LLM Pool Statistics")
        print("-" * 80)
        print(f"Total LLM Calls: {pool_stats['total_calls']}")
        print(f"Successful: {pool_stats['successful_calls']}")
        print(f"Failed: {pool_stats['failed_calls']}")
        print(f"Fallback: {pool_stats['fallback_calls']}")
        print(f"Success Rate: {pool_stats['success_rate']:.1%}")
        print()
        print("Model Usage:")
        for model, count in pool_stats['model_usage'].items():
            percentage = (count / pool_stats['total_calls'] * 100) if pool_stats['total_calls'] > 0 else 0
            print(f"  {model}: {count} calls ({percentage:.1f}%)")
        print()

        print(f"[OK] Saved to: {sim_dir}")
        print()

        return True

    except Exception as e:
        logger.error(f"Simulation failed: {e}", exc_info=True)
        print(f"\n[ERROR] {e}")
        return False

    finally:
        # LLM Pool 종료
        pool.shutdown()


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
