"""
Code-Based Agents
계산/관리/최적화 담당
"""

import logging
from typing import Any, Dict, List, Optional
from .base_agent import CodeBasedAgent, AgentTask
import json

logger = logging.getLogger(__name__)


class WorldStateCalculator(CodeBasedAgent):
    """세계 상태의 수치 계산"""

    def __init__(self):
        super().__init__(
            agent_id="world_state_calculator",
            agent_name="World State Calculator"
        )

    def execute_code(self, task: AgentTask) -> Dict[str, Any]:
        """세계 상태 계산"""
        entities = task.input.get('entities', [])
        events = task.input.get('events', [])
        previous_state = task.context.get('previous_world_state', {})

        return {
            'population': len([e for e in entities if e.get('is_alive', True)]),
            'total_wealth': sum(e.get('wealth', 0) for e in entities),
            'gini_coefficient': self._calculate_gini(entities),
            'inflation_rate': self._estimate_inflation(events, previous_state),
            'unemployment_rate': self._estimate_unemployment(entities),
            'social_tension': self._calculate_social_tension(entities, events),
            'political_stability': self._calculate_political_stability(entities),
            'age_distribution': self._calculate_age_distribution(entities)
        }

    def _calculate_gini(self, entities: List[Dict]) -> float:
        """지니 계수 계산"""
        wealths = sorted([e.get('wealth', 0) for e in entities])
        if len(wealths) < 2:
            return 0.0

        n = len(wealths)
        cumsum = 0
        for i, w in enumerate(wealths):
            cumsum += (i + 1) * w

        total_wealth = sum(wealths)
        if total_wealth == 0:
            return 0.0

        return (2 * cumsum / (n * total_wealth)) - (n + 1) / n

    def _estimate_inflation(self, events: List[Dict], previous_state: Dict) -> float:
        """인플레이션 추정"""
        previous_inflation = previous_state.get('inflation_rate', 0.0)

        # 이벤트 기반 조정
        economic_events = [e for e in events if e.get('type') == 'economic']
        shock_count = len([e for e in economic_events if e.get('severity', 'low') == 'high'])

        adjustment = shock_count * 0.05
        new_inflation = previous_inflation * 0.9 + adjustment
        return min(0.3, max(-0.1, new_inflation))

    def _estimate_unemployment(self, entities: List[Dict]) -> float:
        """실업률 추정"""
        working_age = [e for e in entities if 18 <= e.get('age', 0) <= 65]
        unemployed = [e for e in working_age if e.get('occupation') is None]

        if not working_age:
            return 0.0

        return len(unemployed) / len(working_age)

    def _calculate_social_tension(self, entities: List[Dict], events: List[Dict]) -> float:
        """사회적 긴장도 계산"""
        # 불만족한 Entity의 비율
        discontented = [e for e in entities if e.get('sentiment', 0) < -0.5]
        tension_from_entities = len(discontented) / max(len(entities), 1)

        # 사회적 이벤트
        social_events = [e for e in events if e.get('type') in ['political', 'social']]
        tension_from_events = min(len(social_events) * 0.1, 0.5)

        return min(1.0, (tension_from_entities + tension_from_events) / 2)

    def _calculate_political_stability(self, entities: List[Dict]) -> float:
        """정치적 안정성 계산"""
        loyalty_scores = [e.get('loyalty_to_authority', 0.5) for e in entities]
        avg_loyalty = sum(loyalty_scores) / len(loyalty_scores) if loyalty_scores else 0.5

        return avg_loyalty

    def _calculate_age_distribution(self, entities: List[Dict]) -> Dict[str, int]:
        """연령 분포 계산"""
        distribution = {
            'children': 0,      # 0-17
            'working_age': 0,   # 18-65
            'elderly': 0        # 65+
        }

        for entity in entities:
            age = entity.get('age', 0)
            if age < 18:
                distribution['children'] += 1
            elif age <= 65:
                distribution['working_age'] += 1
            else:
                distribution['elderly'] += 1

        return distribution


class ProbabilityCalculator(CodeBasedAgent):
    """확률 계산 및 난수 생성"""

    def __init__(self):
        super().__init__(
            agent_id="probability_calculator",
            agent_name="Probability Calculator"
        )

    def execute_code(self, task: AgentTask) -> Dict[str, Any]:
        """확률 계산"""
        task_type = task.task_type.lower()

        if 'birth_death' in task_type:
            return self._calculate_birth_death_probabilities(task)
        elif 'event' in task_type:
            return self._calculate_event_probabilities(task)
        else:
            return {'error': f'Unknown task type: {task_type}'}

    def _calculate_birth_death_probabilities(self, task: AgentTask) -> Dict[str, Any]:
        """출생/사망 확률 계산"""
        current_population = task.input.get('current_population', 0)
        target_population = task.input.get('target_population', 1000)
        social_tension = task.input.get('social_tension', 0.0)
        economic_status = task.input.get('economic_status', 0.5)

        # 기본 확률
        base_birth_rate = 0.03
        base_death_rate = 0.02

        # 인구 압력
        if current_population > target_population:
            birth_multiplier = 0.5
            death_multiplier = 1.5
        else:
            ratio = current_population / max(target_population, 1)
            birth_multiplier = 1.0 + (1.0 - ratio) * 0.5
            death_multiplier = 0.8

        # 사회적 영향
        birth_rate = base_birth_rate * birth_multiplier * (1 - social_tension * 0.3)
        death_rate = base_death_rate * death_multiplier * (1 + social_tension * 0.2)

        # 경제 상태
        birth_rate *= (0.7 + economic_status * 0.6)
        death_rate *= (1.3 - economic_status * 0.4)

        return {
            'birth_probability': min(0.1, max(0.001, birth_rate)),
            'death_probability': min(0.1, max(0.001, death_rate))
        }

    def _calculate_event_probabilities(self, task: AgentTask) -> Dict[str, Any]:
        """사건 확률 계산"""
        events = task.input.get('events', [])
        context_modifiers = task.input.get('context_modifiers', {})

        adjusted_events = []
        for event in events:
            base_prob = event.get('base_probability', 0.1)

            # 맥락 기반 조정
            for modifier_key, modifier_value in context_modifiers.items():
                if modifier_key in event.get('applicable_modifiers', []):
                    base_prob *= modifier_value

            adjusted_events.append({
                'event_id': event.get('id'),
                'adjusted_probability': min(1.0, max(0.0, base_prob))
            })

        return {
            'events': adjusted_events,
            'total_probability': sum(e['adjusted_probability'] for e in adjusted_events)
        }


class EventConsistencyValidator(CodeBasedAgent):
    """이벤트 간 일관성 검증"""

    def __init__(self):
        super().__init__(
            agent_id="event_consistency_validator",
            agent_name="Event Consistency Validator"
        )

    def execute_code(self, task: AgentTask) -> Dict[str, Any]:
        """일관성 검증"""
        events = task.input.get('events', [])
        entity_states = task.input.get('entity_states', {})

        conflicts = []

        # 시공간 충돌 감지
        conflicts.extend(self._detect_spatiotemporal_conflicts(events))

        # 논리적 모순 감지
        conflicts.extend(self._detect_logical_inconsistencies(events, entity_states))

        return {
            'conflicts': conflicts,
            'is_consistent': len(conflicts) == 0,
            'conflict_count': len(conflicts)
        }

    def _detect_spatiotemporal_conflicts(self, events: List[Dict]) -> List[Dict]:
        """시공간 충돌 감지"""
        conflicts = []
        events_by_time_location = {}

        for event in events:
            key = (event.get('timestamp'), event.get('location'))
            if key not in events_by_time_location:
                events_by_time_location[key] = []
            events_by_time_location[key].append(event)

        # 같은 시공간의 모순된 이벤트 확인
        for (timestamp, location), group in events_by_time_location.items():
            if len(group) > 1:
                for i, e1 in enumerate(group):
                    for e2 in group[i+1:]:
                        if self._are_contradictory(e1, e2):
                            conflicts.append({
                                'type': 'spatiotemporal_conflict',
                                'event1': e1.get('id'),
                                'event2': e2.get('id'),
                                'timestamp': timestamp,
                                'location': location
                            })

        return conflicts

    def _detect_logical_inconsistencies(self, events: List[Dict],
                                       entity_states: Dict) -> List[Dict]:
        """논리적 모순 감지"""
        conflicts = []

        for event in events:
            for participant_id in event.get('participants', []):
                state = entity_states.get(participant_id, {})

                # 죽은 Entity의 행동
                if state.get('is_dead') and event.get('type') != 'memory':
                    conflicts.append({
                        'type': 'dead_entity_action',
                        'event_id': event.get('id'),
                        'entity_id': participant_id
                    })

                # 위치 모순
                if (state.get('location') and
                    event.get('location') and
                    state['location'] != event['location']):
                    conflicts.append({
                        'type': 'location_mismatch',
                        'event_id': event.get('id'),
                        'entity_id': participant_id,
                        'expected_location': state['location'],
                        'event_location': event['location']
                    })

        return conflicts

    def _are_contradictory(self, event1: Dict, event2: Dict) -> bool:
        """두 이벤트가 모순되는지 확인"""
        # 간단한 구현: 같은 Entity가 다른 행동을 하는 경우
        participants1 = set(event1.get('participants', []))
        participants2 = set(event2.get('participants', []))

        if not participants1.intersection(participants2):
            return False

        # 이벤트 유형이 상충하는 경우
        conflicting_types = [
            ('death', 'action'),
            ('birth', 'death'),
        ]

        type1 = event1.get('type')
        type2 = event2.get('type')

        return (type1, type2) in conflicting_types or (type2, type1) in conflicting_types


class EmergentEventDetector(CodeBasedAgent):
    """창발적 이벤트 감지"""

    def __init__(self):
        super().__init__(
            agent_id="emergent_event_detector",
            agent_name="Emergent Event Detector"
        )

    def execute_code(self, task: AgentTask) -> Dict[str, Any]:
        """창발적 이벤트 감지"""
        entities = task.input.get('entities', [])
        events = task.input.get('events', [])
        world_state = task.context.get('world_state', {})

        patterns = []

        # 집단 불만 패턴
        patterns.extend(self._detect_collective_discontent(entities, events))

        # 조직 형성 패턴
        patterns.extend(self._detect_organization_formation(entities, events))

        # 경제 패턴
        patterns.extend(self._detect_economic_patterns(entities, world_state))

        return {
            'patterns': patterns,
            'pattern_count': len(patterns),
            'requires_emergent_event': any(p.get('threshold_reached') for p in patterns)
        }

    def _detect_collective_discontent(self, entities: List[Dict], events: List[Dict]) -> List[Dict]:
        """집단 불만 감지"""
        patterns = []

        discontented = [e for e in entities if e.get('sentiment', 0) < -0.5]
        discontent_level = sum(abs(e.get('sentiment', 0)) for e in discontented)

        UPRISING_THRESHOLD = 5.0

        if discontent_level > UPRISING_THRESHOLD:
            patterns.append({
                'pattern_type': 'collective_discontent',
                'participating_entities': [e.get('id') for e in discontented],
                'threshold_reached': True,
                'intensity': discontent_level / UPRISING_THRESHOLD
            })

        return patterns

    def _detect_organization_formation(self, entities: List[Dict], events: List[Dict]) -> List[Dict]:
        """조직 형성 감지"""
        patterns = []

        # 빈번한 상호작용 감지
        interaction_count = {}
        for event in events:
            participants = event.get('participants', [])
            for i, p1 in enumerate(participants):
                for p2 in participants[i+1:]:
                    key = tuple(sorted([p1, p2]))
                    interaction_count[key] = interaction_count.get(key, 0) + 1

        ORGANIZATION_THRESHOLD = 5
        for (e1, e2), count in interaction_count.items():
            if count > ORGANIZATION_THRESHOLD:
                patterns.append({
                    'pattern_type': 'organization_formation',
                    'participating_entities': [e1, e2],
                    'threshold_reached': True,
                    'interaction_intensity': count
                })

        return patterns

    def _detect_economic_patterns(self, entities: List[Dict], world_state: Dict) -> List[Dict]:
        """경제 패턴 감지"""
        patterns = []

        # 부의 집중
        wealths = [e.get('wealth', 0) for e in entities]
        if wealths:
            top_10_percent = sorted(wealths, reverse=True)[:max(1, len(wealths) // 10)]
            concentration = sum(top_10_percent) / sum(wealths) if sum(wealths) > 0 else 0

            if concentration > 0.5:  # 상위 10%가 50% 이상 소유
                patterns.append({
                    'pattern_type': 'wealth_concentration',
                    'threshold_reached': True,
                    'concentration_ratio': concentration
                })

        return patterns
