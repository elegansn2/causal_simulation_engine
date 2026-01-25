"""
인과추론 시뮬레이션 엔진 메인 엔트리포인트
"""

import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime

from core.initialization import SimulationInitializer, InteractiveInitializer
from core.turn_orchestrator import TurnOrchestrator
from infrastructure.disk_io_manager import DiskIOManager


# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('simulation.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class SimulationRunner:
    """시뮬레이션 실행기"""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logger

    def create_new_simulation(self, interactive: bool = True, entities: int = None, turns: int = None) -> None:
        """새로운 시뮬레이션 생성"""
        self.logger.info("Creating new simulation...")

        # 시뮬레이션 디렉토리 생성
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        sim_dir = self.base_dir / f"simulation_{timestamp}"
        sim_dir.mkdir(parents=True, exist_ok=True)

        # 초기화
        initializer = SimulationInitializer(sim_dir)

        if interactive:
            # 사용자 입력 받기
            interactive_init = InteractiveInitializer()
            user_config = interactive_init.prompt_user()
        else:
            # 기본 설정 사용
            user_config = {
                'start_year': 1900,
                'end_year': 2000,
                'initial_population': entities if entities is not None else 100,
                'target_population': 1000,
                'location_description': '마을',
                'cultural_context': '근대 전환기',
                'protagonist_name': '김철수',
                'protagonist_birth_year': 1981,
                'protagonist_gender': 'male',
                'protagonist_background': '평민',
                'turns_per_year': 4
            }

        # 파라미터가 명시적으로 제공된 경우 덮어쓰기
        if entities is not None:
            user_config['initial_population'] = entities

        # 초기화 실행
        init_data = initializer.initialize_from_user_input(user_config)

        # 시뮬레이션 실행 준비
        disk_io = DiskIOManager(sim_dir)
        orchestrator = TurnOrchestrator(init_data['config'], disk_io)
        orchestrator.initialize_simulation(
            init_data['entities'],
            init_data['world_state']
        )

        self.logger.info(f"Simulation initialized at {sim_dir}")

        # 시뮬레이션 실행
        self._run_simulation(orchestrator, sim_dir, max_turns=turns)

    def resume_simulation(self, checkpoint_id: str) -> None:
        """시뮬레이션 재개"""
        self.logger.info(f"Resuming simulation from checkpoint: {checkpoint_id}")

        # 체크포인트 찾기
        checkpoint_path = self.base_dir / checkpoint_id

        if not checkpoint_path.exists():
            self.logger.error(f"Checkpoint not found: {checkpoint_path}")
            sys.exit(1)

        initializer = SimulationInitializer(checkpoint_path.parent)
        loaded = initializer.load_from_checkpoint(str(checkpoint_path))

        if not loaded:
            self.logger.error("Failed to load checkpoint")
            sys.exit(1)

        # 시뮬레이션 재개
        disk_io = DiskIOManager(checkpoint_path.parent)
        orchestrator = TurnOrchestrator(loaded['config'], disk_io)

        orchestrator.initialize_simulation(
            loaded['entities'],
            loaded['snapshot']['world_state']
        )
        orchestrator.current_turn = loaded['current_turn']
        orchestrator.current_year = loaded['current_year']

        self.logger.info("Simulation resumed")
        self._run_simulation(orchestrator, checkpoint_path.parent)

    def list_simulations(self) -> None:
        """사용 가능한 시뮬레이션 목록"""
        sims = list(self.base_dir.glob('simulation_*'))

        if not sims:
            print("No simulations found")
            return

        print(f"\n사용 가능한 시뮬레이션 ({len(sims)}개):\n")

        for sim_dir in sorted(sims, reverse=True):
            disk_io = DiskIOManager(sim_dir)
            stats = disk_io.get_simulation_stats()

            print(f"📁 {sim_dir.name}")
            print(f"   Turn: {stats['turn_count']}")
            print(f"   Entity: {stats['entity_count']}")
            print(f"   Size: {stats['total_size_mb']:.2f} MB")
            print()

    def _run_simulation(self, orchestrator: TurnOrchestrator, sim_dir: Path, max_turns: int = None) -> None:
        """시뮬레이션 실행"""
        self.logger.info("Starting simulation execution...")

        # 파라미터가 없으면 기본값 40 사용
        max_turns = max_turns if max_turns is not None else 40

        try:
            snapshots = orchestrator.run_simulation(max_turns=max_turns)

            # 최종 통계
            stats = orchestrator.get_statistics()

            print("\n=== 시뮬레이션 완료 ===\n")
            print(f"Total Turns: {stats['turns_executed']}")
            print(f"Final Year: {stats['current_year']}")
            print(f"Total Entities: {stats['total_entities']}")
            print(f"Living Entities: {stats['living_entities']}")
            print(f"Total Events: {stats['total_events']}")
            print(f"Memory Usage: {stats['memory_usage_mb']:.2f} MB")
            print(f"Disk Usage: {stats['disk_stats']['total_size_mb']:.2f} MB\n")

            print(f"Simulation saved to: {sim_dir}\n")

            # post-simulation evaluation 실행 (evaluate flag가 True일 때)
            # 현재는 기본적으로 실행하도록 설정
            try:
                from core.evaluation import evaluate_simulation_drama
                evaluate_simulation_drama(sim_dir)
            except Exception as eval_e:
                self.logger.error(f"Post-simulation evaluation failed: {eval_e}")

        except Exception as e:
            self.logger.error(f"Simulation failed: {e}", exc_info=True)
            sys.exit(1)


def main():
    """메인 함수"""
    parser = argparse.ArgumentParser(
        description='인과추론 시뮬레이션 엔진'
    )

    parser.add_argument(
        '--init', '-i',
        action='store_true',
        help='새로운 시뮬레이션 생성 (대화형 모드)'
    )

    parser.add_argument(
        '--init-simple', '-s',
        action='store_true',
        help='새로운 시뮬레이션 생성 (기본 설정)'
    )

    parser.add_argument(
        '--entities', '-n',
        type=int,
        help='초기 Entity 수 (기본: 100)'
    )

    parser.add_argument(
        '--turns', '-t',
        type=int,
        help='실행할 Turn 수 (기본: 40)'
    )

    parser.add_argument(
        '--resume', '-r',
        type=str,
        help='체크포인트에서 시뮬레이션 재개 (checkpoint_id)'
    )

    parser.add_argument(
        '--list', '-l',
        action='store_true',
        help='사용 가능한 시뮬레이션 목록'
    )

    parser.add_argument(
        '--base-dir', '-d',
        type=str,
        default='./simulations',
        help='시뮬레이션 기본 디렉토리 (기본: ./simulations)'
    )

    args = parser.parse_args()

    base_dir = Path(args.base_dir)
    runner = SimulationRunner(base_dir)

    if args.init:
        runner.create_new_simulation(interactive=True, entities=args.entities, turns=args.turns)
    elif args.init_simple:
        runner.create_new_simulation(interactive=False, entities=args.entities, turns=args.turns)
    elif args.resume:
        runner.resume_simulation(args.resume)
    elif args.list:
        runner.list_simulations()
    else:
        parser.print_help()


if __name__ == '__main__':
    main()
