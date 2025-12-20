"""
Turn Orchestrator
Turn 단위의 시뮬레이션 실행 조율
"""

import logging
import time
from typing import Dict, List, Any, Optional
from dataclasses import asdict
from datetime import datetime

from core.schemas import (
    TurnSnapshot, WorldState, Entity, Event, SimulationTime,
    EntityState, CausalEdge
)
from agents.base_agent import AgentTask
from infrastructure.memory_manager import MemoryManager
from infrastructure.disk_io_manager import DiskIOManager
from infrastructure.probability_engine import ProbabilityEngine
from infrastructure.graph_manager import (
    EntityGraphManager, CausalGraphManager, GenealogyManager
)
from agents.llm_agents import (
    EntityLifeStoryGenerator, CharacterPsychologySimulator,
    NarrativeEventGenerator, WorldNarrativeGenerator
)
from agents.code_agents import (
    WorldStateCalculator, ProbabilityCalculator,
    EventConsistencyValidator, EmergentEventDetector
)
from agents.hybrid_agents import (
    WorldStateAgent, EventReconciliationAgent, GenealogyTracker
)

logger = logging.getLogger(__name__)


class TurnOrchestrator:
    """Turn 단위 시뮬레이션 오케스트레이션"""

    def __init__(self, config, disk_io_manager: DiskIOManager):
        self.config = config
        self.disk_io_manager = disk_io_manager
        self.memory_manager = MemoryManager(max_memory_mb=512)
        self.probability_engine = ProbabilityEngine(seed=config.random_seed)

        # Managers
        self.entity_graph = EntityGraphManager()
        self.causal_graph = CausalGraphManager()
        self.genealogy = GenealogyManager()

        # Agents
        self.entity_life_story_gen = EntityLifeStoryGenerator()
        self.psychology_sim = CharacterPsychologySimulator()
        self.narrative_event_gen = NarrativeEventGenerator()
        self.world_narrative_gen = WorldNarrativeGenerator()

        self.world_state_calc = WorldStateCalculator()
        self.probability_calc = ProbabilityCalculator()
        self.consistency_validator = EventConsistencyValidator()
        self.emergent_detector = EmergentEventDetector()

        self.world_state_agent = WorldStateAgent()
        self.event_reconciliation = EventReconciliationAgent()
        self.genealogy_tracker = GenealogyTracker()

        # State
        self.current_turn = 0
        self.current_year = config.start_year
        self.entities: Dict[str, Entity] = {}
        self.world_state: Optional[WorldState] = None
        self.all_events: List[Event] = []

    def initialize_simulation(self, entities: Dict[str, Entity],
                            initial_world_state: WorldState) -> None:
        """시뮬레이션 초기화"""
        self.entities = entities
        self.world_state = initial_world_state

        # 그래프 초기화
        for entity_id, entity in entities.items():
            self.entity_graph.add_entity(entity_id, asdict(entity))

            # 계보 초기화
            self.genealogy.add_person(
                entity_id,
                entity.birth_year,
                entity.death_year
            )

        logger.info(f"Initialized simulation with {len(entities)} entities")

    def execute_turn(self) -> TurnSnapshot:
        """단일 Turn 실행"""
        start_time = time.time()

        logger.info(f"Executing turn {self.current_turn} (year {self.current_year})")

        # PHASE 1: PREPARATION
        self._phase_preparation()

        # PHASE 2: WORLD SIMULATION
        world_context = self._phase_world_simulation()

        # PHASE 3: ENTITY SIMULATION (병렬 처리 권장)
        entity_results = self._phase_entity_simulation(world_context)

        # PHASE 4: RECONCILIATION
        reconciled_events = self._phase_reconciliation(entity_results)

        # PHASE 5: DRAMATIC SELECTION
        selected_events = self._phase_dramatic_selection(reconciled_events)

        # PHASE 6: STATE UPDATE
        self._phase_state_update(entity_results, selected_events)

        # PHASE 7: PERSISTENCE
        turn_snapshot = self._phase_persistence(selected_events)

        # PHASE 8: NEXT TURN PREPARATION
        self._phase_next_turn_preparation()

        execution_time = time.time() - start_time
        turn_snapshot.execution_time = execution_time

        logger.info(f"Turn {self.current_turn} completed in {execution_time:.2f}s")

        return turn_snapshot

    def _phase_preparation(self) -> None:
        """준비 단계"""
        logger.debug("PHASE 1: PREPARATION")

        # 메모리 상태 확인
        if self.memory_manager.should_compress():
            logger.info("Triggering memory compression...")
            # 압축 실행

        # 난수 컨텍스트 생성
        self.random_context = self.probability_engine.generate_random_context(
            self.current_turn
        )

    def _phase_world_simulation(self) -> Dict[str, Any]:
        """세계 시뮬레이션 단계"""
        logger.debug("PHASE 2: WORLD SIMULATION")

        # World State Agent 실행
        task = AgentTask(
            task_id=f'world_state_{self.current_turn}',
            task_type='world_state_calculation',
            input={
                'entities': [asdict(e) for e in self.entities.values()],
                'events': self.all_events[-10:],  # 최근 이벤트
                'year': self.current_year,
                'turn': self.current_turn
            },
            context={
                'previous_world_state': asdict(self.world_state) if self.world_state else {},
                'world_context': {}
            }
        )

        result = self.world_state_agent.execute(task)

        if 'error' not in result:
            # Extract numerical state and remove conflicting keys
            numerical_state = result.get('numerical_state', {}).copy()
            numerical_state.pop('as_of_turn', None)
            numerical_state.pop('as_of_year', None)

            self.world_state = WorldState(
                as_of_turn=self.current_turn,
                as_of_year=self.current_year,
                **numerical_state
            )

        return {
            'numerical_state': result.get('numerical_state', {}),
            'narrative': result.get('narrative_description', {}),
            'atmosphere': result.get('combined_view', {}).get('atmosphere', '')
        }

    def _phase_entity_simulation(self, world_context: Dict) -> List[Dict]:
        """Entity 시뮬레이션 단계"""
        logger.debug("PHASE 3: ENTITY SIMULATION")

        entity_results = []

        # 중요도순으로 정렬
        importance_order = {'S': 0, 'A': 1, 'B': 2, 'C': 3}
        sorted_entities = sorted(
            self.entities.items(),
            key=lambda x: importance_order.get(str(x[1].importance), 4)
        )

        total_entities = min(20, len(sorted_entities))
        print(f"\n{'='*80}")
        print(f"Turn {self.current_turn} ({self.current_year}년) - 엔티티 시뮬레이션 ({total_entities}개)")
        print(f"{'='*80}\n")

        for idx, (entity_id, entity) in enumerate(sorted_entities[:20], 1):  # 프로토타입: 상위 20개만
            # Entity Life Story 생성
            life_story_task = AgentTask(
                task_id=f'life_story_{entity_id}_{self.current_turn}',
                task_type='entity_life_story',
                input={
                    'entity_profile': asdict(entity),
                    'time_span': {'from': self.current_turn, 'to': self.current_turn + 1},
                    'random_hints': self.random_context.hints
                },
                context={
                    'world_context': world_context
                }
            )

            life_story = self.entity_life_story_gen.execute(life_story_task)

            # 실시간 라이프 스토리 출력
            self._print_entity_life_story(entity_id, entity, life_story, idx, total_entities)

            # Psychology 시뮬레이션
            psychology_task = AgentTask(
                task_id=f'psychology_{entity_id}_{self.current_turn}',
                task_type='character_psychology',
                input={
                    'entity_id': entity_id,
                    'personality_profile': asdict(entity.personality),
                    'current_emotional_state': {
                        'primary_emotion': 'neutral',
                        'intensity': 0.5
                    },
                    'recent_experiences': entity.life_events[-5:] if entity.life_events else []
                },
                context={
                    'world_context': world_context,
                    'life_story': life_story
                }
            )

            psychology = self.psychology_sim.execute(psychology_task)

            entity_results.append({
                'entity_id': entity_id,
                'life_story': life_story,
                'psychology': psychology,
                'events': life_story.get('key_events', [])
            })

        print(f"\n{'='*80}\n")
        return entity_results

    def _print_entity_life_story(self, entity_id: str, entity: Entity,
                                 life_story: Dict[str, Any], idx: int, total: int) -> None:
        """엔티티 라이프 스토리 실시간 출력"""
        print(f"\n{'━'*80}")
        print(f"📖 엔티티 스토리 [{idx}/{total}]")
        print(f"{'─'*80}")
        print(f"🧑 이름: {entity.name} (ID: {entity_id})")
        print(f"📅 나이: {self.current_year - entity.birth_year}세")
        print(f"⭐ 중요도: {entity.importance}")
        print(f"{'─'*80}")

        # 서사
        narrative = life_story.get('narrative', '')
        if narrative:
            print(f"\n📝 서사:")
            print(f"  {narrative}")

        # 주요 사건
        key_events = life_story.get('key_events', [])
        if key_events:
            print(f"\n⚡ 주요 사건:")
            for i, event in enumerate(key_events, 1):
                print(f"  {i}. {event}")

        # 내면 변화
        internal_changes = life_story.get('internal_changes', {})
        if internal_changes:
            print(f"\n💭 내면 변화:")
            for key, value in internal_changes.items():
                print(f"  • {key}: {value}")

        # 외적 변화
        external_changes = life_story.get('external_changes', {})
        if external_changes:
            print(f"\n🌍 외적 변화:")
            for key, value in external_changes.items():
                print(f"  • {key}: {value}")

        # 결정
        decisions = life_story.get('decisions_made', [])
        if decisions:
            print(f"\n🎯 결정:")
            for i, decision in enumerate(decisions, 1):
                print(f"  {i}. {decision}")

        # 미래의 씨앗
        seeds = life_story.get('seeds_for_future', [])
        if seeds:
            print(f"\n🌱 미래의 씨앗:")
            for i, seed in enumerate(seeds, 1):
                print(f"  {i}. {seed}")

        print(f"{'━'*80}")

    def _phase_reconciliation(self, entity_results: List[Dict]) -> List[Event]:
        """조정 단계 (충돌 해결)"""
        logger.debug("PHASE 4: RECONCILIATION")

        # 모든 Entity 결과를 이벤트로 변환
        events = []
        for result in entity_results:
            for event_desc in result.get('events', []):
                events.append(Event(
                    description=event_desc,
                    participants=[result['entity_id']],
                    timestamp=SimulationTime(self.current_turn, self.current_year)
                ))

        # Event Reconciliation Agent 실행
        reconciliation_task = AgentTask(
            task_id=f'event_reconciliation_{self.current_turn}',
            task_type='event_reconciliation',
            input={
                'events': [asdict(e) for e in events],
                'entity_states': {
                    eid: asdict(e.current_state(self.current_turn))
                    if e.current_state(self.current_turn) else {}
                    for eid, e in self.entities.items()
                }
            },
            context={}
        )

        reconciled = self.event_reconciliation.execute(reconciliation_task)

        return events

    def _phase_dramatic_selection(self, events: List[Event]) -> List[Event]:
        """드라마틱 선택 단계"""
        logger.debug("PHASE 5: DRAMATIC SELECTION")

        # 임팩트 점수 계산
        for event in events:
            event.impact_score = self.probability_engine.rng.random()

        # 드라마 선택
        narrative_tension = self.world_state.social_tension if self.world_state else 0.5
        selected = []

        for event in sorted(events, key=lambda e: e.impact_score, reverse=True)[:10]:
            selected.append(event)

        return selected

    def _phase_state_update(self, entity_results: List[Dict], events: List[Event]) -> None:
        """상태 업데이트 단계"""
        logger.debug("PHASE 6: STATE UPDATE")

        # Entity 상태 업데이트
        for result in entity_results:
            entity_id = result['entity_id']
            if entity_id in self.entities:
                state = EntityState(
                    entity_id=entity_id,
                    as_of_turn=self.current_turn,
                    location="unknown",  # 실제로는 Life Story에서 추출
                    is_alive=True
                )
                self.entities[entity_id].state_history[self.current_turn] = state

        # 그래프 업데이트
        for event in events:
            # 인과 관계 추가
            if event.caused_by:
                for cause_id in event.caused_by:
                    self.causal_graph.add_edge(
                        cause_id, event.id,
                        relationship='causes',
                        weight=0.7
                    )

        self.all_events.extend(events)

    def _phase_persistence(self, events: List[Event]) -> TurnSnapshot:
        """영속성 단계 (저장)"""
        logger.debug("PHASE 7: PERSISTENCE")

        snapshot = TurnSnapshot(
            turn_number=self.current_turn,
            timestamp=SimulationTime(self.current_turn, self.current_year),
            world_state=self.world_state,
            entities=self.entities,
            events=events[:10]  # 상위 10개 이벤트
        )

        # 저장
        self.disk_io_manager.save_turn(asdict(snapshot))

        # Entity 저장
        for entity_id, entity in self.entities.items():
            self.disk_io_manager.save_entity(entity_id, asdict(entity))

        # 체크포인트 (매 10 Turn마다)
        if self.current_turn % 10 == 0:
            self.disk_io_manager.create_checkpoint(asdict(snapshot))

        return snapshot

    def _phase_next_turn_preparation(self) -> None:
        """다음 Turn 준비"""
        logger.debug("PHASE 8: NEXT TURN PREPARATION")

        self.current_turn += 1

        # 년도 업데이트
        turns_per_year = self.config.turns_per_year
        if self.current_turn % turns_per_year == 0:
            self.current_year += 1

        logger.debug(f"Next turn: {self.current_turn} (year {self.current_year})")

    def run_simulation(self, max_turns: Optional[int] = None) -> List[TurnSnapshot]:
        """전체 시뮬레이션 실행"""
        max_turns = max_turns or self.config.max_turns or 100
        snapshots = []

        logger.info(f"Starting simulation: {max_turns} turns")

        for turn in range(max_turns):
            if self.current_year > self.config.end_year:
                logger.info(f"Reached end year {self.config.end_year}")
                break

            snapshot = self.execute_turn()
            snapshots.append(snapshot)

            # 진행 상황 로깅
            if self.current_turn % 10 == 0:
                logger.info(f"Progress: {self.current_turn}/{max_turns} turns, "
                           f"Year {self.current_year}")

        logger.info("Simulation completed")
        return snapshots

    def get_statistics(self) -> Dict[str, Any]:
        """시뮬레이션 통계"""
        return {
            'turns_executed': self.current_turn,
            'current_year': self.current_year,
            'total_entities': len(self.entities),
            'living_entities': len([e for e in self.entities.values()
                                   if e.is_alive_at(self.current_year)]),
            'total_events': len(self.all_events),
            'memory_usage_mb': self.memory_manager.get_memory_usage(),
            'disk_stats': self.disk_io_manager.get_simulation_stats()
        }
