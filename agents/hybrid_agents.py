"""
Hybrid Agents
LLM과 Code를 결합하여 사용
"""

import json
import logging
from typing import Any, Dict, List, Optional
from .base_agent import HybridAgent, AgentTask, ExecutionMethod

logger = logging.getLogger(__name__)


class WorldStateAgent(HybridAgent):
    """세계 상태의 수치 관리(Code) + 서술(LLM)"""

    def __init__(self):
        super().__init__(
            agent_id="world_state_agent",
            agent_name="World State Agent"
        )

    def execute(self, task: AgentTask) -> Dict[str, Any]:
        """세계 상태 계산 및 서술 생성"""
        try:
            # Phase 1: Code - 수치 계산
            numerical_state = self._calculate_numerical_state(task)

            # Phase 2: LLM - 서술 생성
            narrative_description = self._generate_narrative(numerical_state, task)

            result = {
                'numerical_state': numerical_state,
                'narrative_description': narrative_description,
                'combined_view': {
                    'year': numerical_state.get('as_of_year'),
                    'population': numerical_state.get('population'),
                    'tension': numerical_state.get('social_tension'),
                    'atmosphere': narrative_description.get('atmosphere'),
                    'summary': narrative_description.get('narrative_summary')
                }
            }

            self.log_execution(task.task_id, ExecutionMethod.HYBRID, True, result)
            return result

        except Exception as e:
            logger.error(f"World state generation failed: {e}")
            self.log_execution(task.task_id, ExecutionMethod.HYBRID, False, error=str(e))
            return {'error': str(e)}

    def _calculate_numerical_state(self, task: AgentTask) -> Dict[str, Any]:
        """Code: 수치 계산"""
        entities = task.input.get('entities', [])
        previous_state = task.context.get('previous_world_state', {})
        events = task.input.get('events', [])

        # events를 dict로 변환 (Event 객체일 수 있음)
        events_list = []
        for e in events:
            if isinstance(e, dict):
                events_list.append(e)
            elif hasattr(e, '__dict__'):
                events_list.append(e.__dict__)
            else:
                events_list.append({})

        living_entities = [e for e in entities if e.get('is_alive', True)]

        return {
            'as_of_year': task.input.get('year'),
            'as_of_turn': task.input.get('turn'),
            'population': len(living_entities),
            'total_wealth': sum(e.get('wealth', 0) for e in entities),
            'gini_coefficient': self._calculate_gini(entities),
            'inflation_rate': self._estimate_inflation(events_list, previous_state),
            'unemployment_rate': self._estimate_unemployment(entities),
            'social_tension': self._calculate_social_tension(entities, events_list),
            'political_stability': self._calculate_political_stability(entities),
            'age_distribution': self._calculate_age_distribution(entities)
        }

    def _generate_narrative(self, state: Dict[str, Any], task: AgentTask) -> Dict[str, str]:
        """LLM: 서술 생성"""
        prompt = f"""다음은 현재 세계의 수치적 상태입니다:

[경제 지표]
총부: {state.get('total_wealth'):.2f}
지니 계수: {state.get('gini_coefficient'):.3f}
인플레이션율: {state.get('inflation_rate'):.1%}
실업률: {state.get('unemployment_rate'):.1%}

[인구 통계]
총인구: {state.get('population')}
연령분포: {state.get('age_distribution')}

[사회적 상태]
사회적 긴장도: {state.get('social_tension'):.1f}
정치적 안정성: {state.get('political_stability'):.2f}

이 숫자들이 의미하는 세계의 상태를 서술해주세요:
1. 일반 주민이 느끼는 일상의 분위기
2. 지배층과 피지배층의 관계
3. 눈에 보이지 않는 잠재적 변화의 조짐
4. 이 상태가 지속될 경우 예상되는 변화

서술은 객관적 보고서가 아닌, 소설의 배경 묘사처럼 작성하세요.
"""

        # 프로토타입: 더미 응답
        return {
            'narrative_summary': self._generate_summary_placeholder(state),
            'atmosphere': self._generate_atmosphere_placeholder(state),
            'tensions': self._identify_tensions(state),
            'opportunities': self._identify_opportunities(state)
        }

    def _generate_summary_placeholder(self, state: Dict[str, Any]) -> str:
        """요약 생성 (프로토타입)"""
        year = state.get('as_of_year')
        population = state.get('population')
        tension = state.get('social_tension', 0)

        if tension > 0.7:
            return f"{year}년, 인구 {population}명의 이 세계는 격동의 시대로 접어들고 있다..."
        elif tension > 0.4:
            return f"{year}년, 세계는 불안정한 평형 상태에 있다..."
        else:
            return f"{year}년, 비교적 평온한 시대가 계속되고 있다..."

    def _generate_atmosphere_placeholder(self, state: Dict[str, Any]) -> str:
        """분위기 생성"""
        tension = state.get('social_tension', 0.5)
        stability = state.get('political_stability', 0.5)

        if tension > 0.6 and stability < 0.4:
            return "불안감과 기대감이 뒤섞인 시대"
        elif tension < 0.4:
            return "평온하고 안정적인 일상"
        else:
            return "변화의 조짐이 감도는 시대"

    def _identify_tensions(self, state: Dict[str, Any]) -> List[str]:
        """긴장 요소 파악"""
        tensions = []

        if state.get('gini_coefficient', 0.5) > 0.5:
            tensions.append("심각한 부의 불평등")

        if state.get('unemployment_rate', 0) > 0.1:
            tensions.append("높은 실업률")

        if state.get('social_tension', 0) > 0.5:
            tensions.append("사회적 긴장 고조")

        return tensions

    def _identify_opportunities(self, state: Dict[str, Any]) -> List[str]:
        """기회 요소 파악"""
        opportunities = []

        if state.get('population', 0) > 500:
            opportunities.append("충분한 인적 자원")

        if state.get('total_wealth', 0) > 100:
            opportunities.append("경제적 자원의 풍요")

        return opportunities

    def _calculate_gini(self, entities: List[Dict]) -> float:
        """지니 계수"""
        wealths = sorted([e.get('wealth', 0) for e in entities])
        if len(wealths) < 2:
            return 0.0
        n = len(wealths)
        cumsum = sum((i + 1) * w for i, w in enumerate(wealths))
        total_wealth = sum(wealths)
        return (2 * cumsum / (n * total_wealth)) - (n + 1) / n if total_wealth > 0 else 0.0

    def _estimate_inflation(self, events: List[Dict], previous_state: Dict) -> float:
        """인플레이션"""
        previous = previous_state.get('inflation_rate', 0.0)
        economic_shocks = len([e for e in events if e.get('severity') == 'high'])
        return min(0.3, max(-0.1, previous * 0.9 + economic_shocks * 0.05))

    def _estimate_unemployment(self, entities: List[Dict]) -> float:
        """실업률"""
        working_age = [e for e in entities if 18 <= e.get('age', 0) <= 65]
        if not working_age:
            return 0.0
        unemployed = len([e for e in working_age if not e.get('occupation')])
        return unemployed / len(working_age)

    def _calculate_social_tension(self, entities: List[Dict], events: List[Dict]) -> float:
        """사회적 긴장도"""
        discontented = len([e for e in entities if e.get('sentiment', 0) < -0.5])
        social_events = len([e for e in events if e.get('type') in ['political', 'social']])
        return min(1.0, (discontented / max(len(entities), 1) + social_events * 0.1) / 2)

    def _calculate_political_stability(self, entities: List[Dict]) -> float:
        """정치적 안정성"""
        loyalty_scores = [e.get('loyalty_to_authority', 0.5) for e in entities]
        return sum(loyalty_scores) / len(loyalty_scores) if loyalty_scores else 0.5

    def _calculate_age_distribution(self, entities: List[Dict]) -> Dict[str, int]:
        """연령분포"""
        dist = {'children': 0, 'working_age': 0, 'elderly': 0}
        for e in entities:
            age = e.get('age', 0)
            if age < 18:
                dist['children'] += 1
            elif age <= 65:
                dist['working_age'] += 1
            else:
                dist['elderly'] += 1
        return dist


class EventReconciliationAgent(HybridAgent):
    """여러 Event의 충돌 감지(Code) + 해결(LLM)"""

    def __init__(self):
        super().__init__(
            agent_id="event_reconciliation_agent",
            agent_name="Event Reconciliation Agent"
        )

    def execute(self, task: AgentTask) -> Dict[str, Any]:
        """충돌 감지 및 해결"""
        try:
            # Phase 1: Code - 충돌 감지
            conflicts = self._detect_conflicts(task)

            if not conflicts:
                return {
                    'conflicts': [],
                    'is_consistent': True,
                    'resolved_events': task.input.get('events', [])
                }

            # Phase 2: LLM - 충돌 해결
            resolved_events = self._resolve_conflicts(conflicts, task)

            result = {
                'conflicts_detected': len(conflicts),
                'conflicts': conflicts,
                'resolution_count': len([r for r in resolved_events if r.get('was_modified')]),
                'resolved_events': resolved_events,
                'new_bridge_events': [r for r in resolved_events if r.get('is_bridge_event')]
            }

            self.log_execution(task.task_id, ExecutionMethod.HYBRID, True, result)
            return result

        except Exception as e:
            logger.error(f"Event reconciliation failed: {e}")
            return {'error': str(e)}

    def _detect_conflicts(self, task: AgentTask) -> List[Dict]:
        """Code: 충돌 감지"""
        events = task.input.get('events', [])
        entity_states = task.input.get('entity_states', {})

        conflicts = []

        # 시공간 충돌
        from collections import defaultdict
        events_by_time_loc = defaultdict(list)

        for event in events:
            # timestamp를 hashable하게 변환
            timestamp = event.get('timestamp', {})
            if isinstance(timestamp, dict):
                # dict 형태일 경우 tuple로 변환
                time_key = (timestamp.get('turn', -1), timestamp.get('year', -1))
            else:
                time_key = (str(timestamp), )

            location = event.get('location', 'unknown')
            key = (time_key, location)
            events_by_time_loc[key].append(event)

        for (timestamp, location), group in events_by_time_loc.items():
            if len(group) > 1:
                for i, e1 in enumerate(group):
                    for e2 in group[i+1:]:
                        if self._are_contradictory(e1, e2):
                            conflicts.append({
                                'type': 'spatiotemporal_conflict',
                                'event1_id': e1.get('id'),
                                'event2_id': e2.get('id'),
                                'timestamp': timestamp,
                                'location': location,
                                'description': f"두 사건이 같은 시간, 같은 장소에서 일어날 수 없음"
                            })

        # 논리적 모순
        for event in events:
            for participant in event.get('participants', []):
                state = entity_states.get(participant, {})

                if state.get('is_dead') and event.get('type') != 'memory':
                    conflicts.append({
                        'type': 'logical_inconsistency',
                        'event_id': event.get('id'),
                        'entity_id': participant,
                        'description': "죽은 인물이 행동을 하고 있음"
                    })

        return conflicts

    def _resolve_conflicts(self, conflicts: List[Dict], task: AgentTask) -> List[Dict]:
        """LLM: 충돌 해결"""
        events = task.input.get('events', [])
        resolved_events = []

        for event in events:
            was_modified = False

            for conflict in conflicts:
                if conflict['event_id'] == event.get('id') or \
                   conflict.get('event1_id') == event.get('id') or \
                   conflict.get('event2_id') == event.get('id'):

                    # 프로토타입: 간단한 해결
                    if conflict['type'] == 'logical_inconsistency':
                        event['was_modified'] = True
                        event['modification_note'] = "메모리 또는 정신적 환각으로 재해석됨"
                        was_modified = True

            resolved_events.append({
                **event,
                'was_modified': was_modified
            })

        return resolved_events

    def _are_contradictory(self, event1: Dict, event2: Dict) -> bool:
        """두 이벤트가 모순되는지 확인"""
        # 간단한 구현
        participants1 = set(event1.get('participants', []))
        participants2 = set(event2.get('participants', []))

        if not participants1.intersection(participants2):
            return False

        # 상충하는 이벤트 타입
        conflicting_pairs = [
            ('death', 'birth'),
            ('marriage', 'divorce'),
        ]

        type1 = event1.get('type')
        type2 = event2.get('type')

        return (type1, type2) in conflicting_pairs or (type2, type1) in conflicting_pairs


class GenealogyTracker(HybridAgent):
    """계보 추적 (그래프 관리 + 서술 생성)"""

    def __init__(self):
        super().__init__(
            agent_id="genealogy_tracker",
            agent_name="Genealogy Tracker"
        )

    def execute(self, task: AgentTask) -> Dict[str, Any]:
        """계보 추적 및 스토리 생성"""
        try:
            # Phase 1: Code - 가계도 관리
            genealogy_graph = self._update_genealogy(task)

            # Phase 2: LLM - 계보 서사 생성
            genealogy_narrative = self._generate_genealogy_narrative(genealogy_graph, task)

            result = {
                'genealogy_graph': genealogy_graph,
                'genealogy_narrative': genealogy_narrative,
                'lineage_depth': self._calculate_lineage_depth(genealogy_graph)
            }

            self.log_execution(task.task_id, ExecutionMethod.HYBRID, True, result)
            return result

        except Exception as e:
            logger.error(f"Genealogy tracking failed: {e}")
            return {'error': str(e)}

    def _update_genealogy(self, task: AgentTask) -> Dict[str, Any]:
        """Code: 가계도 업데이트"""
        entities = task.input.get('entities', [])

        # 간단한 가계도 구조
        genealogy = {
            'people': [],
            'relationships': []
        }

        for entity in entities:
            genealogy['people'].append({
                'id': entity.get('id'),
                'name': entity.get('name'),
                'birth_year': entity.get('birth_year'),
                'death_year': entity.get('death_year')
            })

        # 관계 추가 (family_relationships에서 추출)
        for entity in entities:
            for rel_id, relationship in entity.get('family_relationships', {}).items():
                genealogy['relationships'].append({
                    'from': entity.get('id'),
                    'to': rel_id,
                    'type': relationship.get('type')
                })

        return genealogy

    def _generate_genealogy_narrative(self, genealogy: Dict, task: AgentTask) -> str:
        """LLM: 계보 서사 생성"""
        protagonist_id = task.context.get('protagonist_id')

        prompt = f"""이 가계도를 바탕으로 계보의 이야기를 작성하세요:

[가계도 정보]
총 인물 수: {len(genealogy.get('people', []))}
관계 수: {len(genealogy.get('relationships', []))}
주인공: {protagonist_id}

한 가문의 여러 세대에 걸친 역사와 변화를 서술하세요.
특별히 주인공이 어떻게 탄생했는지, 어떤 역사적 배경을 가지고 있는지를 포함하세요."""

        # 프로토타입: 더미 응답
        return f"이것은 계보의 이야기입니다. 여러 세대에 걸쳐 이 가문은 많은 변화를 겪었습니다..."

    def _calculate_lineage_depth(self, genealogy: Dict) -> int:
        """계보의 깊이 계산"""
        # 간단한 구현: 관계 수 기반
        return len(genealogy.get('relationships', []))
