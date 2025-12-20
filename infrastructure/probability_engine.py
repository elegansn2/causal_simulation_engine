"""
Probability Engine Agent
확률 계산, 난수 생성, 통계적 시뮬레이션
비결정적 결과를 위한 핵심 엔진
"""

import random
import logging
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class RandomContext:
    """Turn의 난수 컨텍스트"""
    seed: int
    hints: Dict[str, List[str]]
    abstract_prompt: str


class ProbabilityEngine:
    """확률 계산 및 난수 생성"""

    def __init__(self, seed: Optional[int] = None):
        self.rng = np.random.default_rng(seed)
        self.base_seed = seed
        self.turn_count = 0

    def set_seed(self, seed: int) -> None:
        """난수 생성기 시드 설정"""
        self.rng = np.random.default_rng(seed)
        self.base_seed = seed

    def weighted_choice(self, options: List[Any], weights: List[float]) -> Any:
        """가중치 기반 무작위 선택"""
        weights = np.array(weights, dtype=float)

        # 정규화
        if weights.sum() == 0:
            weights = np.ones_like(weights)
        weights = weights / weights.sum()

        return self.rng.choice(options, p=weights)

    def sample_event_probability(
        self,
        base_probability: float,
        context_modifiers: Optional[List[float]] = None
    ) -> float:
        """기본 확률에 맥락 가중치 적용"""
        prob = base_probability

        if context_modifiers:
            for modifier in context_modifiers:
                prob *= modifier

        return min(1.0, max(0.0, prob))

    def roll_for_event(self, probability: float) -> bool:
        """확률 기반 사건 발생 여부"""
        return self.rng.random() < probability

    def sample_from_normal(self, mean: float, std: float) -> float:
        """정규분포에서 샘플링"""
        return self.rng.normal(mean, std)

    def sample_from_exponential(self, rate: float) -> float:
        """지수분포에서 샘플링 (사건 간 시간)"""
        return self.rng.exponential(1.0 / rate)

    def sample_personality_trait(self, current_value: float, event_impact: float) -> float:
        """성격 특성 변화 샘플링"""
        shift = self.rng.normal(0, event_impact)
        new_value = current_value + shift
        return np.clip(new_value, 0, 1)

    def sample_emotional_intensity(self, base_intensity: float, stress_level: float) -> float:
        """감정 강도 샘플링"""
        # 스트레스가 높을수록 감정 강도의 변동이 커짐
        shift = self.rng.normal(0, stress_level * 0.3)
        intensity = base_intensity + shift
        return np.clip(intensity, -1, 1)

    def monte_carlo_simulation(
        self,
        scenario: Dict[str, Any],
        simulator_func,
        n_simulations: int = 1000
    ) -> Dict[str, Any]:
        """몬테카를로 시뮬레이션"""
        outcomes = []

        for _ in range(n_simulations):
            outcome = simulator_func(scenario)
            outcomes.append(outcome)

        # 결과 분석
        return {
            'outcomes': outcomes,
            'mean': np.mean(outcomes) if isinstance(outcomes[0], (int, float)) else None,
            'std': np.std(outcomes) if isinstance(outcomes[0], (int, float)) else None,
            'distribution': self._analyze_distribution(outcomes)
        }

    def _analyze_distribution(self, outcomes: List[Any]) -> Dict[str, Any]:
        """결과 분포 분석"""
        if not outcomes:
            return {}

        if isinstance(outcomes[0], (int, float)):
            outcomes_arr = np.array(outcomes)
            return {
                'min': float(np.min(outcomes_arr)),
                'max': float(np.max(outcomes_arr)),
                'median': float(np.median(outcomes_arr)),
                'q25': float(np.percentile(outcomes_arr, 25)),
                'q75': float(np.percentile(outcomes_arr, 75))
            }
        else:
            # 범주형 데이터 - 빈도수
            from collections import Counter
            counts = Counter(outcomes)
            return {
                'most_common': counts.most_common(5),
                'unique_outcomes': len(counts)
            }

    def sample_life_event_timing(
        self,
        base_probability: float,
        context_modifiers: Optional[List[float]] = None,
        turns_per_year: int = 4
    ) -> Optional[int]:
        """생애 사건 발생 시점 샘플링"""
        adjusted_prob = self.sample_event_probability(base_probability, context_modifiers)

        # 포아송 과정으로 다음 사건까지의 시간 계산
        if adjusted_prob > 0:
            time_until_event = self.rng.exponential(1.0 / adjusted_prob)
            turns = int(time_until_event * turns_per_year)
            return turns
        else:
            return None

    def select_dramatic_event(
        self,
        events: List[Dict[str, Any]],
        narrative_tension: float = 0.5,
        selection_strategy: str = "dramatic"
    ) -> Optional[Dict[str, Any]]:
        """드라마틱한 이벤트 선택"""
        if not events:
            return None

        if selection_strategy == "dramatic":
            # Low Probability + High Impact 이벤트 부스트
            adjusted_probs = []

            for event in events:
                base_prob = event.get('base_probability', 0.1)
                impact = event.get('impact_score', 0.5)

                # 드라마 부스트: 임팩트 높고 확률 낮을수록 부스트
                drama_boost = (impact * (1 - base_prob) * narrative_tension) * 0.1
                adjusted_prob = base_prob + drama_boost
                adjusted_probs.append(min(adjusted_prob, 0.5))

        elif selection_strategy == "random":
            # 균등 확률
            adjusted_probs = [1.0] * len(events)

        else:
            # 기본 확률 사용
            adjusted_probs = [e.get('base_probability', 0.1) for e in events]

        return self.weighted_choice(events, adjusted_probs)

    def generate_random_context(self, turn: int) -> RandomContext:
        """Turn의 난수 컨텍스트 생성"""
        # 턴별 고유 시드 생성
        turn_seed = (self.base_seed or 0) + turn if self.base_seed else turn + int.from_bytes(
            np.random.bytes(4), 'big'
        )

        # 랜덤 힌트 단어
        hint_words = self._sample_random_words(5)
        hint_emotions = self._sample_random_emotions(3)
        hint_numbers = self._sample_random_numbers(3)

        abstract_prompt = self._generate_abstract_prompt(turn)

        return RandomContext(
            seed=turn_seed,
            hints={
                'words': hint_words,
                'emotions': hint_emotions,
                'numbers': hint_numbers
            },
            abstract_prompt=abstract_prompt
        )

    def _sample_random_words(self, count: int) -> List[str]:
        """랜덤 단어 샘플링"""
        word_pool = [
            "폭풍", "비밀", "우연", "그림자", "약속",
            "거울", "불꽃", "길", "낡은 책", "편지",
            "열쇠", "성", "정원", "다리", "배",
            "손", "노래", "시간", "꿈", "운명",
            "결심", "순간", "변화", "연결", "끝",
            "시작", "거짓", "진실", "고통", "기쁨"
        ]
        return [word_pool[int(i) % len(word_pool)]
                for i in self.rng.integers(0, len(word_pool), count)]

    def _sample_random_emotions(self, count: int) -> List[str]:
        """랜덤 감정 샘플링"""
        emotions = [
            "불안", "희망", "분노", "슬픔", "기쁨",
            "절망", "설렘", "외로움", "후회", "감사",
            "질투", "용서", "증오", "사랑", "배신"
        ]
        return [emotions[int(i) % len(emotions)]
                for i in self.rng.integers(0, len(emotions), count)]

    def _sample_random_numbers(self, count: int) -> List[int]:
        """랜덤 숫자 샘플링"""
        return [int(self.rng.integers(1, 1000)) for _ in range(count)]

    def _generate_abstract_prompt(self, turn: int) -> str:
        """추상적 프롬프트 생성"""
        prompts = [
            "이번 Turn에서 '거울'의 이미지를 은유적으로 활용하세요",
            "무언가가 되돌려받는 카르마의 힘을 표현해보세요",
            "작은 결정이 큰 변화로 이어지는 나비효과를 포함하세요",
            "숨겨진 진실이 드러나는 순간을 만들어보세요",
            "서로 다른 세계선이 만나는 교차점을 표현하세요",
            "과거의 유령이 현재를 그림자처럼 드리우도록 하세요",
            "예측 불가능한 연결고리를 만들어보세요",
            "감정의 파도가 몰려오는 듯한 장면을 그려보세요"
        ]
        return prompts[turn % len(prompts)]

    def calculate_birth_death_probabilities(
        self,
        current_population: int,
        target_population: int,
        social_tension: float,
        economic_status: float
    ) -> Tuple[float, float]:
        """출생/사망 확률 계산"""
        # 기본 확률
        base_birth_rate = 0.03  # 3%
        base_death_rate = 0.02  # 2%

        # 인구 압력
        population_ratio = current_population / max(target_population, 1)
        if population_ratio > 1.0:
            # 초과 인구 시 출생 감소, 사망 증가
            birth_multiplier = 0.5
            death_multiplier = 1.5
        else:
            birth_multiplier = 1.0 + (1.0 - population_ratio) * 0.5
            death_multiplier = 0.8

        # 사회적 긴장도
        birth_rate = base_birth_rate * birth_multiplier * (1 - social_tension * 0.3)
        death_rate = base_death_rate * death_multiplier * (1 + social_tension * 0.2)

        # 경제 상태
        birth_rate *= (0.7 + economic_status * 0.6)
        death_rate *= (1.3 - economic_status * 0.4)

        return (
            np.clip(birth_rate, 0.001, 0.1),
            np.clip(death_rate, 0.001, 0.1)
        )

    def get_entropy_pool(self, size: int = 32) -> bytes:
        """엔트로피 풀 생성"""
        return np.random.bytes(size)


class CasualtySimulator:
    """인과 관계 기반 시뮬레이터"""

    def __init__(self, probability_engine: ProbabilityEngine):
        self.prob_engine = probability_engine

    def simulate_event_cascade(
        self,
        initial_event: Dict[str, Any],
        causality_network: Dict[str, List[str]],
        n_steps: int = 5
    ) -> List[Dict[str, Any]]:
        """사건의 연쇄 효과 시뮬레이션"""
        cascade = [initial_event]
        current_node = initial_event.get('id')

        for _ in range(n_steps):
            if current_node not in causality_network:
                break

            next_events = causality_network[current_node]
            if not next_events:
                break

            # 인과 네트워크에서 다음 사건 선택
            next_event = self.prob_engine.weighted_choice(
                next_events,
                [0.5] * len(next_events)  # 균등 분포
            )

            cascade.append({'id': next_event, 'caused_by': current_node})
            current_node = next_event

        return cascade

    def calculate_counterfactual_probability(
        self,
        event_id: str,
        causality_network: Dict[str, List[str]],
        affected_events: Dict[str, float]
    ) -> Dict[str, float]:
        """반사실적 분석: 사건이 없었을 때 영향"""
        impact = {}

        for affected_id, probability in affected_events.items():
            # 사건 제거 시 감소하는 확률
            if event_id in causality_network and affected_id in causality_network[event_id]:
                counterfactual_prob = probability * 0.3  # 30% 확률로 감소
            else:
                counterfactual_prob = probability

            impact[affected_id] = {
                'original_probability': probability,
                'counterfactual_probability': counterfactual_prob,
                'impact': probability - counterfactual_prob
            }

        return impact
