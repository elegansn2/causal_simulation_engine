#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
빠른 데모 - 3개 엔티티, 2턴만 실행
"""
import sys
import io
import logging
from pathlib import Path
from datetime import datetime

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler()]
)

from core.initialization import SimulationInitializer
from core.turn_orchestrator import TurnOrchestrator
from infrastructure.disk_io_manager import DiskIOManager

print("=" * 80)
print("인과추론 시뮬레이션 엔진 - 빠른 데모")
print("3개 엔티티 x 2턴 실행")
print("=" * 80)
print()

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
sim_dir = Path(f"./simulations/quick_demo_{timestamp}")
sim_dir.mkdir(parents=True, exist_ok=True)

print(f"시뮬레이션 디렉토리: {sim_dir}\n")

initializer = SimulationInitializer(sim_dir)

user_config = {
    'start_year': 1900,
    'end_year': 1901,
    'initial_population': 20,
    'target_population': 30,
    'location_description': '작은 마을',
    'cultural_context': '근대 전환기',
    'protagonist_name': '김철수',
    'protagonist_birth_year': 1880,
    'protagonist_gender': 'male',
    'protagonist_background': '평민',
    'turns_per_year': 2
}

print("초기화 중...")
init_data = initializer.initialize_from_user_input(user_config)
print(f"초기 엔티티: {len(init_data['entities'])}개")
print()

disk_io = DiskIOManager(sim_dir)
orchestrator = TurnOrchestrator(init_data['config'], disk_io)
orchestrator.initialize_simulation(
    init_data['entities'],
    init_data['world_state']
)

print("시뮬레이션 시작!\n")

try:
    snapshots = orchestrator.run_simulation(max_turns=2)
    
    print("\n" + "=" * 80)
    print("시뮬레이션 완료!")
    print("=" * 80)
    
    stats = orchestrator.get_statistics()
    print(f"\n총 턴: {stats['turns_executed']}")
    print(f"최종 연도: {stats['current_year']}")
    print(f"총 엔티티: {stats['total_entities']}")
    print(f"이벤트: {stats['total_events']}")
    print()
    
except Exception as e:
    print(f"\n오류: {e}")
    import traceback
    traceback.print_exc()
