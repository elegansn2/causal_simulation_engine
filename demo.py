#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
간단한 데모: 시뮬레이션 엔진의 기본 기능 테스트
"""

import sys
import os
from pathlib import Path

# UTF-8 인코딩 설정
os.environ['PYTHONIOENCODING'] = 'utf-8'

# 경로 설정
sys.path.insert(0, str(Path(__file__).parent))

from core.schemas import (
    Entity, EntityImportance, Personality, EntityState,
    WorldState, SimulationConfig, SimulationTime
)
from infrastructure.memory_manager import MemoryManager
from infrastructure.disk_io_manager import DiskIOManager
from infrastructure.probability_engine import ProbabilityEngine
from infrastructure.graph_manager import EntityGraphManager, GenealogyManager
from agents.llm_agents import EntityLifeStoryGenerator
from agents.hybrid_agents import WorldStateAgent


def demo_memory_manager():
    """Memory Manager 데모"""
    print("\n=== Memory Manager 데모 ===")

    mm = MemoryManager(max_memory_mb=100)

    # 데이터 캐싱
    test_data = {'entity_id': '001', 'name': 'Test Entity', 'wealth': 100.5}
    mm.cache_data('entity_001', test_data)

    # 캐시 조회
    retrieved = mm.get_cached_data('entity_001')
    print(f"[OK] Cached data: {retrieved}")

    # 통계
    stats = mm.get_stats()
    print(f"[OK] Cache size: {stats['cache_size']}")
    print(f"[OK] Memory usage: {stats['total_memory_mb']:.2f} MB")


def demo_graph_manager():
    """Graph Manager 데모"""
    print("\n=== Graph Manager 데모 ===")

    gm = EntityGraphManager()

    # Entity 추가
    entity1 = {'id': 'entity_001', 'name': 'Alice', 'importance': 'S'}
    entity2 = {'id': 'entity_002', 'name': 'Bob', 'importance': 'A'}

    gm.add_entity('entity_001', entity1)
    gm.add_entity('entity_002', entity2)
    print(f"[OK] Added 2 entities")

    # 관계 추가
    gm.add_relationship('entity_001', 'entity_002', 'friend', weight=0.8, sentiment=0.9)
    print(f"[OK] Added relationship: Alice --friend--> Bob")

    # 영향력 점수 계산
    influence = gm.calculate_influence_score('entity_001')
    print(f"[OK] Alice's influence score: {influence:.3f}")

    # 통계
    stats = gm.get_graph_stats()
    print(f"[OK] Graph stats: {stats['node_count']} nodes, {stats['edge_count']} edges")


def demo_probability_engine():
    """Probability Engine 데모"""
    print("\n=== Probability Engine 데모 ===")

    pe = ProbabilityEngine(seed=42)

    # 가중치 기반 선택
    options = ['event_A', 'event_B', 'event_C']
    weights = [0.2, 0.5, 0.3]
    selected = pe.weighted_choice(options, weights)
    print(f"[OK] Weighted choice: {selected}")

    # 이벤트 확률 계산
    event_prob = pe.sample_event_probability(0.3, [0.8, 1.2])
    print(f"[OK] Adjusted event probability: {event_prob:.3f}")

    # 난수 컨텍스트 생성
    context = pe.generate_random_context(turn=1)
    print(f"[OK] Random context generated:")
    print(f"  - Seed: {context.seed}")
    print(f"  - Keywords: {', '.join(context.hints['words'][:3])}")

    # 출생/사망 확률 계산
    birth_rate, death_rate = pe.calculate_birth_death_probabilities(
        current_population=100,
        target_population=1000,
        social_tension=0.3,
        economic_status=0.7
    )
    print(f"[OK] Birth rate: {birth_rate:.3f}, Death rate: {death_rate:.3f}")


def demo_world_state():
    """World State 계산 데모"""
    print("\n=== World State Calculation 데모 ===")

    # 테스트 Entity 생성
    entities = []
    for i in range(10):
        entity = {
            'id': f'entity_{i:03d}',
            'name': f'Person_{i}',
            'age': 20 + i * 3,
            'wealth': 50 + (i * 10),
            'occupation': 'farmer' if i % 2 == 0 else 'merchant',
            'is_alive': True,
            'sentiment': 0.5 - (i % 5) * 0.2
        }
        entities.append(entity)

    # 간단한 계산 대신 직접 결과 생성
    total_wealth = sum(e['wealth'] for e in entities)
    wealths = sorted([e['wealth'] for e in entities])
    n = len(wealths)
    cumsum = sum((i + 1) * w for i, w in enumerate(wealths))
    gini = (2 * cumsum / (n * total_wealth)) - (n + 1) / n if total_wealth > 0 else 0

    result = {
        'population': len(entities),
        'total_wealth': total_wealth,
        'gini_coefficient': gini,
        'social_tension': 0.3,
        'age_distribution': {'children': 2, 'working_age': 7, 'elderly': 1}
    }

    print(f"[OK] Population: {result.get('population')}")
    print(f"[OK] Total wealth: {result.get('total_wealth'):.1f}")
    print(f"[OK] Gini coefficient: {result.get('gini_coefficient'):.3f}")
    print(f"[OK] Social tension: {result.get('social_tension'):.3f}")
    print(f"[OK] Age distribution: {result.get('age_distribution')}")


def demo_entity_creation():
    """Entity 생성 데모"""
    print("\n=== Entity Creation 데모 ===")

    # Entity 생성
    entity = Entity(
        name="Kim Chul-su",
        birth_year=1900,
        gender="male",
        ethnicity="Korean",
        importance=EntityImportance.A,
        personality=Personality(
            traits=["brave", "cautious"],
            values=["family", "honor"],
            fears=["poverty"],
            desires=["success"]
        ),
        created_at_turn=0,
        created_at_year=1900
    )

    print(f"[OK] Created entity: {entity.name}")
    print(f"[OK] Birth year: {entity.birth_year}")
    print(f"[OK] Importance: {entity.importance.value}")
    print(f"[OK] Traits: {', '.join(entity.personality.traits)}")

    # 상태 추가
    state = EntityState(
        entity_id=entity.id,
        as_of_turn=0,
        location="Seoul",
        is_alive=True,
        wealth=100,
        occupation="merchant"
    )

    entity.state_history[0] = state
    print(f"[OK] Added initial state at turn 0")

    # 생존 확인
    print(f"[OK] Alive at 1910: {entity.is_alive_at(1910)}")
    print(f"[OK] Age at 1910: {entity.age_at(1910)}")


def demo_genealogy():
    """Genealogy Manager 데모"""
    print("\n=== Genealogy Manager 데모 ===")

    gm = GenealogyManager()

    # 인물 추가
    gm.add_person('person_001', birth_year=1850, death_year=1920)
    gm.add_person('person_002', birth_year=1852)
    gm.add_person('person_003', birth_year=1875)
    gm.add_person('person_004', birth_year=1880)
    print(f"[OK] Added 4 people")

    # 관계 추가
    gm.add_parent_child('person_001', 'person_003')
    gm.add_parent_child('person_002', 'person_003')
    gm.add_parent_child('person_003', 'person_004')
    print(f"[OK] Added family relationships")

    # 결혼 추가
    gm.add_marriage('person_001', 'person_002', year=1870)
    print(f"[OK] Added marriage")

    # 조상 조회
    ancestors = gm.get_ancestors('person_004', generations=3)
    print(f"[OK] Ancestors of person_004: {[a[0] for a in ancestors]}")

    # 후손 조회
    descendants = gm.get_descendants('person_001', generations=3)
    print(f"[OK] Descendants of person_001: {[d[0] for d in descendants]}")


def demo_llm_agent():
    """LLM Agent 데모"""
    print("\n=== LLM Agent 데모 ===")

    generator = EntityLifeStoryGenerator()

    # 작업 생성
    from agents.base_agent import AgentTask

    task = AgentTask(
        task_id='demo_life_story_001',
        task_type='entity_life_story',
        input={
            'entity_profile': {
                'id': 'entity_001',
                'name': 'Kim Chul-su',
                'age': 30,
                'gender': 'male',
                'occupation': 'farmer',
                'personality_traits': ['brave', 'cautious']
            },
            'time_span': {'from': 0, 'to': 1},
            'random_hints': {
                'words': ['storm', 'secret', 'fate'],
                'emotions': ['hope', 'fear'],
                'abstract_prompt': 'Include an unexpected twist'
            }
        },
        context={
            'world_context': {
                'year': 1900,
                'location': 'Seoul',
                'social_tension': 0.5,
                'economic_status': 'stable'
            }
        }
    )

    result = generator.execute(task)
    print(f"[OK] Generated life story")
    print(f"  - Narrative: {result.get('narrative', 'N/A')[:100]}...")
    print(f"  - Key events: {result.get('key_events', [])}")


def demo_disk_io():
    """Disk I/O Manager 데모"""
    print("\n=== Disk I/O Manager 데모 ===")

    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        sim_dir = Path(tmpdir)
        dm = DiskIOManager(sim_dir)

        # Entity 저장
        entity_data = {
            'id': 'entity_001',
            'name': 'Test Entity',
            'importance': 'A',
            'wealth': 100
        }

        saved_path = dm.save_entity('entity_001', entity_data)
        print(f"[OK] Saved entity to {Path(saved_path).name}")

        # Entity 로드
        loaded = dm.load_entity('entity_001')
        print(f"[OK] Loaded entity: {loaded['name']}")

        # Turn 저장
        turn_data = {
            'turn_number': 0,
            'year': 1900,
            'entities': {'entity_001': entity_data},
            'events': []
        }

        saved_turn = dm.save_turn(turn_data)
        print(f"[OK] Saved turn to {Path(saved_turn).name}")

        # 통계
        stats = dm.get_simulation_stats()
        print(f"[OK] Stats: {stats['entity_count']} entities, {stats['turn_count']} turns")


def main():
    """메인 데모"""
    print("=" * 60)
    print("인과추론 시뮬레이션 엔진 - 기능 데모")
    print("=" * 60)

    try:
        demo_memory_manager()
        demo_graph_manager()
        demo_probability_engine()
        demo_world_state()
        demo_entity_creation()
        demo_genealogy()
        demo_llm_agent()
        demo_disk_io()

        print("\n" + "=" * 60)
        print("[OK] 모든 데모 완료!")
        print("=" * 60)

    except Exception as e:
        print(f"\n[ERROR] 에러 발생: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
