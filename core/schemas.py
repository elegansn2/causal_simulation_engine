"""
데이터 스키마 정의
프로토콜/타입 힌트 기반 구조 정의
"""

from typing import Any, Dict, List, Optional, Literal, Tuple
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum
import uuid


class EntityImportance(Enum):
    """Entity 중요도 등급"""
    S = "S"  # 주요 주인공
    A = "A"  # 중요 인물
    B = "B"  # 중간 인물
    C = "C"  # 배경 인물


class EventType(Enum):
    """이벤트 타입"""
    PERSONAL = "personal"
    SOCIAL = "social"
    ECONOMIC = "economic"
    POLITICAL = "political"
    NATURAL = "natural"
    EMERGENT = "emergent"


class RelationshipType(Enum):
    """관계 타입"""
    FAMILY = "family"
    ROMANTIC = "romantic"
    PROFESSIONAL = "professional"
    SOCIAL = "social"
    HIERARCHICAL = "hierarchical"
    ANTAGONISTIC = "antagonistic"


@dataclass
class SimulationTime:
    """시뮬레이션 내 시간"""
    turn: int
    year: int
    month: Optional[int] = None
    day: Optional[int] = None

    def __str__(self) -> str:
        if self.month:
            return f"{self.year}-{self.month:02d}-{self.day or 1:02d}"
        return str(self.year)


@dataclass
class Personality:
    """성격 프로필"""
    traits: List[str] = field(default_factory=list)  # ["진취적", "신중함", ...]
    values: List[str] = field(default_factory=list)  # ["가족", "정직", ...]
    fears: List[str] = field(default_factory=list)   # ["빈곤", "외로움", ...]
    desires: List[str] = field(default_factory=list) # ["성공", "사랑", ...]
    temperament: str = ""  # 기질 설명


@dataclass
class EntityRelationship:
    """두 Entity 간 관계"""
    from_entity_id: str
    to_entity_id: str
    relationship_type: RelationshipType
    strength: float = 0.5  # 0-1, 관계의 강도
    sentiment: float = 0.0  # -1(적대) ~ 1(친애)
    history: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "from_entity_id": self.from_entity_id,
            "to_entity_id": self.to_entity_id,
            "relationship_type": self.relationship_type.value,
            "strength": self.strength,
            "sentiment": self.sentiment,
            "history": self.history
        }


@dataclass
class EntityState:
    """특정 Turn의 Entity 상태"""
    entity_id: str
    as_of_turn: int

    # 물리적 상태
    location: str
    is_alive: bool = True
    health: float = 1.0  # 0-1
    age: Optional[int] = None

    # 사회경제적 상태
    wealth: float = 0.5  # 상대적 수치, 0-1
    social_status: float = 0.5  # 0-1
    occupation: Optional[str] = None

    # 심리적 상태
    emotional_state: str = "neutral"
    current_goals: List[str] = field(default_factory=list)
    active_conflicts: List[str] = field(default_factory=list)
    secrets: List[str] = field(default_factory=list)

    # 관계 상태
    loyalty_scores: Dict[str, float] = field(default_factory=dict)  # Entity ID -> loyalty (0-1)
    relationship_sentiments: Dict[str, float] = field(default_factory=dict)  # Entity ID -> sentiment (-1~1)


@dataclass
class LifeEvent:
    """Entity의 인생 사건"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    entity_id: str = ""
    timestamp: SimulationTime = field(default_factory=lambda: SimulationTime(0, 0))
    event_type: EventType = EventType.PERSONAL

    description: str = ""
    narrative: str = ""

    # 영향받는 Entity들
    affected_entities: List[str] = field(default_factory=list)

    # 인과 관계
    caused_by: List[str] = field(default_factory=list)  # Event IDs
    causes: List[str] = field(default_factory=list)     # Event IDs


@dataclass
class Entity:
    """시뮬레이션의 기본 단위 - 개인"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    name: str = ""

    # 기본 인구통계
    birth_year: int = 0
    death_year: Optional[int] = None
    gender: Literal["male", "female", "other"] = "male"
    ethnicity: str = ""

    # 분류
    importance: EntityImportance = EntityImportance.C
    entity_type: Literal["individual", "organization"] = "individual"

    # 성격 및 특성
    personality: Personality = field(default_factory=Personality)

    # 관계
    relationships: Dict[str, EntityRelationship] = field(default_factory=dict)

    # 상태 이력
    state_history: Dict[int, EntityState] = field(default_factory=dict)  # Turn -> State

    # 인생 이벤트 이력
    life_events: List[LifeEvent] = field(default_factory=list)

    # 메타데이터
    created_at_turn: int = 0
    created_at_year: int = 0

    def current_state(self, turn: int) -> Optional[EntityState]:
        """해당 Turn의 상태 조회"""
        if turn in self.state_history:
            return self.state_history[turn]
        # 가장 최근 상태 찾기
        recent_turns = sorted([t for t in self.state_history.keys() if t <= turn], reverse=True)
        if recent_turns:
            return self.state_history[recent_turns[0]]
        return None

    def is_alive_at(self, year: int) -> bool:
        """해당 연도에 생존 중인지 확인"""
        if year < self.birth_year:
            return False
        if self.death_year and year >= self.death_year:
            return False
        return True

    def age_at(self, year: int) -> Optional[int]:
        """해당 연도의 나이"""
        if not self.is_alive_at(year):
            return None
        return year - self.birth_year


@dataclass
class CausalNode:
    """인과 그래프의 노드"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    node_type: Literal["event", "state", "entity", "condition"] = "event"
    timestamp: SimulationTime = field(default_factory=lambda: SimulationTime(0, 0))
    data: Dict[str, Any] = field(default_factory=dict)

    description: str = ""


@dataclass
class CausalEdge:
    """인과 그래프의 간선"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    from_node_id: str = ""
    to_node_id: str = ""

    relationship: Literal["causes", "enables", "prevents", "influences", "correlates"] = "influences"
    weight: float = 0.5  # 인과 강도 (0-1)
    confidence: float = 0.5  # 확신도 (0-1)

    discovered_at_turn: int = 0
    decay_rate: Optional[float] = None
    conditions: List[str] = field(default_factory=list)


@dataclass
class WorldState:
    """특정 시점의 세계 상태"""
    as_of_turn: int
    as_of_year: int

    # 수치적 상태
    population: int = 0
    total_wealth: float = 0.0
    gini_coefficient: float = 0.5  # 불평등 지수
    inflation_rate: float = 0.0
    unemployment_rate: float = 0.0

    # 사회적 상태
    social_tension: float = 0.0  # 0-1, 사회적 긴장도
    political_stability: float = 0.5  # 0-1

    # 서술적 상태
    narrative_summary: str = ""
    atmosphere: str = ""

    # 요약 통계
    age_distribution: Dict[str, int] = field(default_factory=dict)  # age_range -> count
    living_entities_count: int = 0


@dataclass
class Event:
    """시뮬레이션 내 발생한 이벤트"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: SimulationTime = field(default_factory=lambda: SimulationTime(0, 0))

    location: str = ""
    event_type: EventType = EventType.PERSONAL

    # 내용
    description: str = ""
    narrative: str = ""

    # 참여자
    participants: List[str] = field(default_factory=list)  # Entity IDs
    participant_roles: Dict[str, str] = field(default_factory=dict)  # Entity ID -> role

    # 인과 관계
    caused_by: List[str] = field(default_factory=list)  # Event IDs
    causes: List[str] = field(default_factory=list)     # Event IDs

    # 평가
    probability_before: float = 0.0  # 발생 전 확률
    impact_score: float = 0.0  # 임팩트 점수 (0-1)
    narrative_importance: str = "minor"  # minor, moderate, major

    # 후속 처리
    requires_follow_up: bool = False
    seeds_for_future: List[str] = field(default_factory=list)


@dataclass
class SimulationConfig:
    """시뮬레이션 설정"""
    # 기본 설정
    simulation_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    start_year: int = 1900
    end_year: int = 2000

    # 초기 인구
    initial_population: int = 100
    target_population: int = 1000

    # 지리/문화
    location_description: str = ""
    cultural_context: str = ""
    special_rules: List[str] = field(default_factory=list)

    # 주인공 설정
    protagonist_name: str = ""
    protagonist_birth_year: int = 1981
    protagonist_gender: Literal["male", "female"] = "male"
    protagonist_background: str = ""

    # 난수 시드 전략
    random_seed: Optional[int] = None
    seed_strategy: Literal["time_based", "entropy_based", "user_provided"] = "entropy_based"

    # LLM 설정
    llm_temperature: float = 0.9
    llm_top_p: float = 0.95

    # 실행 설정
    turns_per_year: int = 4
    max_turns: Optional[int] = None

    # 메타데이터
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class TurnSnapshot:
    """Turn의 전체 스냅샷"""
    turn_number: int
    timestamp: SimulationTime

    # 상태
    world_state: WorldState
    entities: Dict[str, Entity]  # Entity ID -> Entity

    # 발생한 이벤트
    events: List[Event] = field(default_factory=list)

    # 인과 그래프
    causal_edges: List[CausalEdge] = field(default_factory=list)

    # 메타데이터
    execution_time: float = 0.0
    memory_usage_mb: float = 0.0
