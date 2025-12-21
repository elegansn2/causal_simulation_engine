"""
LLM-Based Agents
창의적 생성 담당
LMStudio API를 통한 로컬 LLM (Gemma3) 사용
"""

import json
import logging
from typing import Any, Dict, Optional, List
from .base_agent import LLMBasedAgent, AgentTask
from infrastructure.llm_client import get_llm_client

logger = logging.getLogger(__name__)


class EntityLifeStoryGenerator(LLMBasedAgent):
    """Entity의 삶을 시뮬레이션하는 LLM Agent"""

    def __init__(self):
        super().__init__(
            agent_id="entity_life_story_generator",
            agent_name="Entity Life Story Generator"
        )

    def execute(self, task: AgentTask) -> Dict[str, Any]:
        """Entity의 Turn별 Life Story 생성"""
        try:
            prompt = self._build_life_story_prompt(task)
            logger.debug(f"Generating life story for {task.input.get('entity_id')}")

            # LLM 호출 (프로토타입: 구조만 반환)
            result = self._simulate_llm_call(prompt, task)

            self.log_execution(task.task_id, self.decide_execution_method(task).method,
                             True, result)
            return result

        except Exception as e:
            logger.error(f"Life story generation failed: {e}")
            self.log_execution(task.task_id, self.decide_execution_method(task).method,
                             False, error=str(e))
            return {'error': str(e)}

    def _build_life_story_prompt(self, task: AgentTask) -> str:
        """Life Story 프롬프트 구성"""
        entity_profile = task.input.get('entity_profile', {})
        world_context = task.context.get('world_context', {})
        time_span = task.input.get('time_span', {})
        random_hints = task.input.get('random_hints', {})

        prompt = f"""당신은 백과사전 인물 역사를 작성하듯이 이 인물의 생애 사건을 기록합니다.

[인물 정보]
이름: {entity_profile.get('name', 'Unknown')}
나이: {entity_profile.get('age', 'Unknown')}
성별: {entity_profile.get('gender', 'Unknown')}
직업: {entity_profile.get('occupation', 'Unknown')}
성격: {', '.join(entity_profile.get('personality_traits', []))}

[시대 배경]
연도: {world_context.get('year', 'Unknown')}
장소: {world_context.get('location', 'Unknown')}
사회적 긴장도: {world_context.get('social_tension', 0.5):.1f}
경제 상황: {world_context.get('economic_status', 'normal')}

[기록 기간]
Turn {time_span.get('from', 0)} ~ {time_span.get('to', 1)}

[작성 원칙]
1. 사전이나 역사서에 나오는 인물 전기처럼 객관적이고 사실적으로 작성
2. 심리 묘사나 감정 서술을 최소화하고 구체적 사건과 행동에 집중
3. "~했다", "~을 결정했다", "~로 이동했다" 등 사실 중심 서술
4. 행동의 동기는 간략하게, 결과는 구체적으로 기술
5. 추상적 표현보다 구체적 사건과 시간, 장소, 인물을 명시

[예시 스타일]
좋은 예: "1900년 3월, 서울로 이주하여 상점을 개업했다. 이는 고향에서의 경제적 어려움에서 벗어나기 위한 결정이었다. 개업 후 6개월 만에 고객을 확보하고 안정적 수입을 얻게 되었다."
나쁜 예: "그는 불안과 두려움 속에서도 용기를 내어 새로운 삶을 향한 여정을 시작했다. 그의 마음속 깊은 곳에서는..."

이 인물의 이 기간 동안의 생애를 위 스타일로 기록하세요.
결과는 다음 JSON 형식으로 제공하세요:
{{
    "narrative": "객관적 사실 중심의 전기 서술 (2-3문장)",
    "key_events": ["구체적 사건1 (시기, 장소, 행동, 결과)", "구체적 사건2", "구체적 사건3"],
    "internal_changes": {{"성향": "변화 사실", "태도": "변화 사실"}},
    "external_changes": {{"직업": "구체적 변화", "거주지": "구체적 변화", "사회적 지위": "구체적 변화"}},
    "decisions_made": ["결정1과 그 동기", "결정2와 그 동기"],
    "seeds_for_future": ["향후 발생 가능한 사건1", "사건2"]
}}
"""
        return prompt

    def _simulate_llm_call(self, prompt: str, task: AgentTask) -> Dict[str, Any]:
        """LMStudio API를 통한 LLM 호출"""
        try:
            client = get_llm_client()
            response = client.generate_json(prompt, max_tokens=1024)

            if response['status'] != 'success':
                logger.warning(f"LLM 호출 실패: {response.get('message', 'Unknown error')}")
                # Fallback: 더미 응답
                return self._generate_fallback_response(task)

            # 중첩된 데이터 구조 처리 (LLM이 {"result": ..., "data": {...}} 형태로 응답)
            raw_data = response.get('data', {})
            data = raw_data.get('data', raw_data) if isinstance(raw_data, dict) else {}

            return {
                'entity_id': task.input.get('entity_profile', {}).get('id'),
                'turn': task.input.get('time_span', {}).get('from'),
                'narrative': data.get('narrative', self._generate_narrative_placeholder(task)),
                'key_events': data.get('key_events', self._generate_key_events(task)),
                'internal_changes': data.get('internal_changes', self._generate_internal_changes()),
                'external_changes': data.get('external_changes', self._generate_external_changes()),
                'decisions_made': data.get('decisions_made', self._generate_decisions()),
                'seeds_for_future': data.get('seeds_for_future', self._generate_seeds())
            }

        except Exception as e:
            logger.error(f"LLM 호출 중 오류: {e}")
            return self._generate_fallback_response(task)

    def _generate_narrative_placeholder(self, task: AgentTask) -> str:
        """서사 생성 (프로토타입)"""
        entity_name = task.input.get('entity_profile', {}).get('name', 'Entity')
        year = task.context.get('world_context', {}).get('year', '미상')
        return f"{year}년, {entity_name}은(는) 일상적인 생활을 유지하며 기존의 직업과 거주지에서 활동했다. 특별한 사건은 기록되지 않았으나, 지역 사회와의 관계를 지속했다."

    def _generate_key_events(self, task: AgentTask) -> List[str]:
        """주요 이벤트 생성"""
        entity_name = task.input.get('entity_profile', {}).get('name', 'Entity')
        year = task.context.get('world_context', {}).get('year', '미상')
        return [
            f"{year}년 초, 일상적인 노동에 종사",
            f"{year}년 중반, 지역 주민들과 교류",
            f"{year}년 말, 특별한 사건 없이 생활 유지"
        ]

    def _generate_internal_changes(self) -> Dict[str, str]:
        """내면 변화"""
        return {
            "성향": "변화 없음",
            "태도": "기존 태도 유지",
            "신념": "기존 신념 유지"
        }

    def _generate_external_changes(self) -> Dict[str, str]:
        """외적 변화"""
        return {
            "직업": "변화 없음",
            "거주지": "기존 거주지 유지",
            "사회적 지위": "변화 없음"
        }

    def _generate_decisions(self) -> List[str]:
        """결정"""
        return [
            "기존 생활 방식을 유지하기로 결정",
            "큰 변화를 피하고 안정을 추구"
        ]

    def _generate_seeds(self) -> List[str]:
        """미래 씨앗"""
        return [
            "지속적인 일상 유지",
            "지역 사회와의 관계 심화 가능성",
            "경제적 안정 추구"
        ]

    def _generate_fallback_response(self, task: AgentTask) -> Dict[str, Any]:
        """LLM 호출 실패 시 fallback 응답"""
        return {
            'entity_id': task.input.get('entity_profile', {}).get('id'),
            'turn': task.input.get('time_span', {}).get('from'),
            'narrative': self._generate_narrative_placeholder(task),
            'key_events': self._generate_key_events(task),
            'internal_changes': self._generate_internal_changes(),
            'external_changes': self._generate_external_changes(),
            'decisions_made': self._generate_decisions(),
            'seeds_for_future': self._generate_seeds()
        }


class CharacterPsychologySimulator(LLMBasedAgent):
    """Entity의 심리 상태와 의사결정을 시뮬레이션"""

    def __init__(self):
        super().__init__(
            agent_id="character_psychology_simulator",
            agent_name="Character Psychology Simulator"
        )

    def execute(self, task: AgentTask) -> Dict[str, Any]:
        """Entity의 심리 상태 및 의사결정 시뮬레이션"""
        try:
            prompt = self._build_psychology_prompt(task)
            logger.debug(f"Simulating psychology for {task.input.get('entity_id')}")

            result = self._simulate_llm_call(prompt, task)

            self.log_execution(task.task_id, self.decide_execution_method(task).method,
                             True, result)
            return result

        except Exception as e:
            logger.error(f"Psychology simulation failed: {e}")
            self.log_execution(task.task_id, self.decide_execution_method(task).method,
                             False, error=str(e))
            return {'error': str(e)}

    def _build_psychology_prompt(self, task: AgentTask) -> str:
        """심리 시뮬레이션 프롬프트"""
        entity_id = task.input.get('entity_id')
        personality = task.input.get('personality_profile', {})
        emotional_state = task.input.get('current_emotional_state', {})
        decision_context = task.input.get('decision_context', {})
        recent_experiences = task.input.get('recent_experiences', [])

        prompt = f"""당신은 이 Entity의 심리를 분석하고 의사결정을 시뮬레이션합니다.

[성격 프로필]
특성: {', '.join(personality.get('traits', []))}
가치관: {', '.join(personality.get('values', []))}
두려움: {', '.join(personality.get('fears', []))}
욕망: {', '.join(personality.get('desires', []))}

[현재 감정 상태]
주된 감정: {emotional_state.get('primary_emotion', 'neutral')}
강도: {emotional_state.get('intensity', 0.5)}
스트레스 수준: {emotional_state.get('stress_level', 0.5)}

[최근 경험]
{json.dumps(recent_experiences, ensure_ascii=False, indent=2)}

[의사결정 상황]
상황: {decision_context.get('situation', '')}
선택지: {json.dumps(decision_context.get('options', []), ensure_ascii=False)}
시간 압박: {decision_context.get('time_pressure', 'none')}
이해관계자: {', '.join(decision_context.get('stakeholders', []))}

[요구사항]
1. 인간 심리의 비합리성, 감정, 무의식적 동기 포함
2. 표면적 이유와 숨겨진 동기 구분
3. 인물의 성격에서 자연스럽게 나오는 의사결정
4. 내적 갈등과 도덕적 딜레마 포함 가능

Entity의 심리 상태와 의사결정을 분석하세요.
결과는 다음 JSON 형식으로 제공하세요:
{{
    "psychological_state": {{
        "conscious_thoughts": ["생각1", "생각2"],
        "unconscious_motivations": ["동기1", "동기2"],
        "emotional_responses": {{"분노": 0.5, "불안": 0.7}}
    }},
    "decision": {{
        "choice": "선택된 옵션",
        "reasoning": "표면적 이유",
        "hidden_motivation": "숨겨진 동기",
        "confidence": 0.7,
        "potential_regret": "후회할 가능성"
    }},
    "internal_conflict": "내적 갈등 설명"
}}
"""
        return prompt

    def _simulate_llm_call(self, prompt: str, task: AgentTask) -> Dict[str, Any]:
        """LMStudio API를 통한 심리 시뮬레이션"""
        try:
            client = get_llm_client()
            response = client.generate_json(prompt, max_tokens=1024)

            if response['status'] != 'success':
                logger.warning(f"LLM 호출 실패: {response.get('message', 'Unknown error')}")
                return self._generate_fallback_psychology(task)

            # 중첩된 데이터 구조 처리
            raw_data = response.get('data', {})
            data = raw_data.get('data', raw_data) if isinstance(raw_data, dict) else {}

            return {
                'entity_id': task.input.get('entity_id'),
                'psychological_state': data.get('psychological_state', {
                    'conscious_thoughts': ["생각1", "생각2"],
                    'unconscious_motivations': ["동기1", "동기2"],
                    'emotional_responses': {'분노': 0.3, '불안': 0.6, '희망': 0.4}
                }),
                'decision': data.get('decision', {
                    'choice': "선택된 옵션",
                    'reasoning': "표면적 이유",
                    'hidden_motivation': "숨겨진 동기",
                    'confidence': 0.7,
                    'potential_regret': "후회의 소지"
                }),
                'internal_conflict': data.get('internal_conflict', "내적 갈등 설명")
            }

        except Exception as e:
            logger.error(f"심리 시뮬레이션 중 오류: {e}")
            return self._generate_fallback_psychology(task)

    def _generate_fallback_psychology(self, task: AgentTask) -> Dict[str, Any]:
        """Fallback 응답"""
        return {
            'entity_id': task.input.get('entity_id'),
            'psychological_state': {
                'conscious_thoughts': ["생각1", "생각2"],
                'unconscious_motivations': ["동기1", "동기2"],
                'emotional_responses': {'분노': 0.3, '불안': 0.6, '희망': 0.4}
            },
            'decision': {
                'choice': "선택된 옵션",
                'reasoning': "표면적 이유",
                'hidden_motivation': "숨겨진 동기",
                'confidence': 0.7,
                'potential_regret': "후회의 소지"
            },
            'internal_conflict': "내적 갈등 설명"
        }


class NarrativeEventGenerator(LLMBasedAgent):
    """사건의 내러티브 생성"""

    def __init__(self):
        super().__init__(
            agent_id="narrative_event_generator",
            agent_name="Narrative Event Generator"
        )

    def execute(self, task: AgentTask) -> Dict[str, Any]:
        """사건의 상세 서사 생성"""
        try:
            event_data = task.input.get('event_data', {})
            context = task.context.get('world_context', {})

            prompt = f"""다음 사건의 상세한 서사를 작성하세요.

[사건 정보]
유형: {event_data.get('type', 'unknown')}
설명: {event_data.get('description', '')}
참여자: {', '.join(event_data.get('participants', []))}
위치: {event_data.get('location', '')}
시간: {event_data.get('timestamp', '')}

[세계 배경]
연도: {context.get('year')}
사회적 분위기: {context.get('atmosphere', '')}

상세하고 드라마틱한 서사를 작성하되, 다음을 포함하세요:
1. 사건이 일어나기 전의 긴장감
2. 참여자들의 감정과 동기
3. 사건의 전개 과정
4. 예상치 못한 반전이나 전개
5. 사건 후의 여파와 영향

결과를 다음 형식으로 제공하세요:
{{
    "narrative": "상세한 서사",
    "key_moments": ["순간1", "순간2"],
    "emotional_arc": {{"시작": "끝": "절정"}},
    "implications": ["영향1", "영향2"]
}}
"""

            result = {
                'event_id': event_data.get('id'),
                'narrative': "이것은 시뮬레이션된 이벤트의 서사입니다...",
                'key_moments': ["순간1", "순간2"],
                'emotional_arc': {"시작": "불안", "절정": "감정적 전환", "끝": "새로운 현실"},
                'implications': ["영향1", "영향2"]
            }

            self.log_execution(task.task_id, self.decide_execution_method(task).method,
                             True, result)
            return result

        except Exception as e:
            logger.error(f"Event narrative generation failed: {e}")
            return {'error': str(e)}


class WorldNarrativeGenerator(LLMBasedAgent):
    """세계 상태의 서술적 설명 생성"""

    def __init__(self):
        super().__init__(
            agent_id="world_narrative_generator",
            agent_name="World Narrative Generator"
        )

    def execute(self, task: AgentTask) -> Dict[str, Any]:
        """세계 상태를 서술적으로 설명"""
        try:
            world_state = task.input.get('world_state', {})

            prompt = f"""다음은 현재 세계의 수치적 상태입니다. 이것이 의미하는 세계의 상태를 서술해주세요.

[경제 지표]
총부: {world_state.get('total_wealth')}
지니 계수: {world_state.get('gini_coefficient')}
인플레이션: {world_state.get('inflation_rate')}
실업률: {world_state.get('unemployment_rate')}

[인구 통계]
총인구: {world_state.get('population')}
연령분포: {world_state.get('age_distribution')}

[사회적 상태]
사회적 긴장도: {world_state.get('social_tension')}
정치적 안정성: {world_state.get('political_stability')}

이 숫자들이 의미하는 것을 다음 관점에서 서술하세요:
1. 일반 주민이 느끼는 일상의 분위기
2. 지배층과 피지배층의 관계
3. 눈에 보이지 않는 잠재적 변화의 조짐
4. 이 상태가 지속될 경우 예상되는 변화

서술은 객관적 보고서가 아닌, 소설의 배경 묘사처럼 작성하세요.

결과를 다음 형식으로 제공하세요:
{{
    "narrative_summary": "전체 서사 요약",
    "atmosphere": "분위기 설명",
    "potential_changes": ["변화1", "변화2"]
}}
"""

            result = {
                'year': world_state.get('as_of_year'),
                'narrative_summary': "이것은 세계 상태의 서술입니다...",
                'atmosphere': "전반적으로 불안정한 분위기",
                'potential_changes': ["봉기의 가능성", "경제 위기"]
            }

            self.log_execution(task.task_id, self.decide_execution_method(task).method,
                             True, result)
            return result

        except Exception as e:
            logger.error(f"World narrative generation failed: {e}")
            return {'error': str(e)}
