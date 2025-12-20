"""
시뮬레이션 초기화 시스템
세계 생성, 초기 Entity 생성, 설정 로드
"""

import logging
import json
from typing import Dict, List, Any, Optional
from pathlib import Path
from dataclasses import asdict
import random

from core.schemas import (
    Entity, EntityImportance, Personality, EntityState,
    WorldState, SimulationConfig, SimulationTime
)
from infrastructure.disk_io_manager import DiskIOManager

logger = logging.getLogger(__name__)

# 한국식 이름 데이터
FIRST_NAMES = {
    'male': ['철수', '민준', '준호', '성호', '영수', '기철', '진호', '상훈', '정한', '현우',
             '동준', '승우', '재훈', '기범', '태호', '규민', '윤호', '석진', '경호', '태영',
             '영호', '인호', '찬호', '명호', '현호', '준영', '준혁', '지훈', '민호', '승준'],
    'female': ['미영', '영희', '정은', '소현', '혜진', '수진', '미나', '은지', '예지', '하진',
               '소영', '지영', '현지', '혜원', '은혜', '유나', '민지', '소지', '예린', '지현',
               '은희', '미현', '정희', '선희', '민정', '하나', '영미', '소희', '지은', '은진']
}

LAST_NAMES = ['김', '이', '박', '최', '정', '강', '조', '윤', '장', '임',
              '한', '오', '서', '신', '권', '황', '안', '송', '홍', '고',
              '곽', '성', '차', '주', '우', '구', '표', '노', '도', '심']

OCCUPATIONS = ['지도자', '선생', '상인', '장인', '농부', '공무원', '의사', '무술가', '예술가',
               '학자', '종교인', '군인', '변호사', '음악가', '시인', '화가', '조각가', '연극배우',
               '가사', '지주', '목수', '대장장이', '어부', '광부', '상인', '약사']


class SimulationInitializer:
    """시뮬레이션 초기화 담당"""

    def __init__(self, simulation_dir: Path):
        self.simulation_dir = simulation_dir
        self.disk_io_manager = DiskIOManager(simulation_dir)

    def initialize_from_user_input(self, user_config: Dict[str, Any]) -> Dict[str, Any]:
        """사용자 입력으로부터 시뮬레이션 초기화"""
        logger.info("Initializing simulation from user input")

        # 설정 객체 생성
        sim_config = self._create_config(user_config)

        # 초기 world state 생성
        world_state = self._create_initial_world_state(sim_config)

        # 초기 Entity들 생성
        entities = self._generate_initial_entities(sim_config)

        # 주인공 생성 (필요시)
        if user_config.get('protagonist_birth_year'):
            protagonist = self._create_protagonist(sim_config, user_config)
            entities[protagonist.id] = protagonist
            logger.info(f"Created protagonist: {protagonist.name}")

        # 계보 초기화 (필요시)
        if user_config.get('create_genealogy'):
            self._generate_genealogy(entities, sim_config)

        # 설정 저장
        self._save_configuration(sim_config, user_config)

        return {
            'config': sim_config,
            'world_state': world_state,
            'entities': entities
        }

    def _create_config(self, user_config: Dict[str, Any]) -> SimulationConfig:
        """설정 객체 생성"""
        return SimulationConfig(
            start_year=user_config.get('start_year', 1900),
            end_year=user_config.get('end_year', 2000),
            initial_population=user_config.get('initial_population', 100),
            target_population=user_config.get('target_population', 1000),
            location_description=user_config.get('location_description', ''),
            cultural_context=user_config.get('cultural_context', ''),
            protagonist_name=user_config.get('protagonist_name', ''),
            protagonist_birth_year=user_config.get('protagonist_birth_year', 1981),
            protagonist_gender=user_config.get('protagonist_gender', 'male'),
            protagonist_background=user_config.get('protagonist_background', ''),
            random_seed=user_config.get('random_seed'),
            turns_per_year=user_config.get('turns_per_year', 4),
            max_turns=user_config.get('max_turns')
        )

    def _create_initial_world_state(self, config: SimulationConfig) -> WorldState:
        """초기 세계 상태 생성"""
        return WorldState(
            as_of_turn=0,
            as_of_year=config.start_year,
            population=config.initial_population,
            total_wealth=config.initial_population * 10.0,
            gini_coefficient=0.5,
            inflation_rate=0.0,
            unemployment_rate=0.05,
            social_tension=0.3,
            political_stability=0.6,
            narrative_summary=f"{config.start_year}년, {config.location_description}의 시작점",
            atmosphere="신비로운 시작의 시간"
        )

    def _generate_initial_entities(self, config: SimulationConfig) -> Dict[str, Entity]:
        """초기 Entity들 생성"""
        entities = {}
        used_names = set()

        # 프로토타입: 기본 인물 생성
        initial_count = min(config.initial_population, 50)  # 최대 50명

        # S급: 지도자/영향력 있는 인물 (2-3명)
        for i in range(2):
            gender = "male" if i == 0 else "female"
            name = self._generate_unique_name(gender, used_names)
            entity = self._create_entity(
                name=name,
                birth_year=config.start_year - 30,
                gender=gender,
                importance=EntityImportance.S,
                occupation="지도자"
            )
            entities[entity.id] = entity
            logger.debug(f"Created S-rank entity: {entity.name}")

        # A급: 중요 인물 (5-10명)
        for i in range(7):
            gender = "male" if i % 2 == 0 else "female"
            name = self._generate_unique_name(gender, used_names)
            entity = self._create_entity(
                name=name,
                birth_year=config.start_year - (20 + i),
                gender=gender,
                importance=EntityImportance.A,
                occupation=self._get_random_occupation()
            )
            entities[entity.id] = entity

        # B급: 중간 인물 (10-20명)
        for i in range(15):
            gender = "male" if i % 2 == 0 else "female"
            name = self._generate_unique_name(gender, used_names)
            entity = self._create_entity(
                name=name,
                birth_year=config.start_year - (10 + i % 15),
                gender=gender,
                importance=EntityImportance.B,
                occupation=self._get_random_occupation()
            )
            entities[entity.id] = entity

        # C급: 배경 인물 (나머지)
        for i in range(initial_count - len(entities)):
            gender = "male" if i % 2 == 0 else "female"
            name = self._generate_unique_name(gender, used_names)
            entity = self._create_entity(
                name=name,
                birth_year=config.start_year - (5 + i % 20),
                gender=gender,
                importance=EntityImportance.C,
                occupation=self._get_random_occupation()
            )
            entities[entity.id] = entity

        logger.info(f"Generated {len(entities)} initial entities")
        return entities

    def _create_entity(self, name: str, birth_year: int, gender: str,
                      importance: EntityImportance,
                      occupation: Optional[str] = None) -> Entity:
        """단일 Entity 생성 - 속성값 동적 초기화"""
        # 중요도에 따른 초기 속성값 결정
        importance_multipliers = {
            EntityImportance.S: {'wealth': 3.0, 'social_status': 0.9, 'health': 0.95},
            EntityImportance.A: {'wealth': 2.0, 'social_status': 0.75, 'health': 0.90},
            EntityImportance.B: {'wealth': 1.2, 'social_status': 0.6, 'health': 0.85},
            EntityImportance.C: {'wealth': 0.8, 'social_status': 0.4, 'health': 0.80}
        }

        multipliers = importance_multipliers.get(importance, importance_multipliers[EntityImportance.C])

        entity = Entity(
            name=name,
            birth_year=birth_year,
            gender=gender,
            ethnicity="한국인",
            importance=importance,
            personality=Personality(
                traits=self._get_random_traits(),
                values=self._get_random_values(),
                fears=self._get_random_fears(),
                desires=self._get_random_desires()
            ),
            created_at_turn=0,
            created_at_year=birth_year
        )

        # 초기 상태 설정 - 중요도별 다양한 속성값
        initial_state = EntityState(
            entity_id=entity.id,
            as_of_turn=0,
            location="마을",
            is_alive=True,
            health=multipliers['health'] + random.uniform(-0.1, 0.1),
            age=0,
            wealth=multipliers['wealth'] + random.uniform(-0.2, 0.2),
            social_status=multipliers['social_status'] + random.uniform(-0.1, 0.1),
            occupation=occupation,
            emotional_state=self._get_random_emotional_state()
        )

        # 속성값을 0~1 범위로 정규화
        initial_state.health = max(0.1, min(1.0, initial_state.health))
        initial_state.wealth = max(0.0, min(5.0, initial_state.wealth))
        initial_state.social_status = max(0.0, min(1.0, initial_state.social_status))

        entity.state_history[0] = initial_state

        return entity

    def _create_protagonist(self, config: SimulationConfig,
                          user_config: Dict[str, Any]) -> Entity:
        """주인공 생성"""
        protagonist = Entity(
            name=config.protagonist_name,
            birth_year=config.protagonist_birth_year,
            gender=config.protagonist_gender,
            ethnicity="한국인",
            importance=EntityImportance.S,
            personality=Personality(
                traits=["주도적", "결단력 있는", "도전적"],
                values=["자유", "정의"],
                fears=["실패"],
                desires=["위대함", "변화"]
            ),
            created_at_turn=0,
            created_at_year=config.protagonist_birth_year
        )

        # 초기 상태
        initial_state = EntityState(
            entity_id=protagonist.id,
            as_of_turn=0,
            location="마을",
            is_alive=True,
            health=1.0,
            age=0,
            wealth=0.5,
            social_status=0.4,
            occupation=user_config.get('protagonist_occupation'),
            emotional_state="앞날을 향한 기대감"
        )

        protagonist.state_history[0] = initial_state
        logger.info(f"Created protagonist: {protagonist.name}")

        return protagonist

    def _generate_genealogy(self, entities: Dict[str, Entity],
                          config: SimulationConfig) -> None:
        """계보 생성"""
        # 프로토타입: S급 인물들에게만 family history 할당
        s_rank_entities = [e for e in entities.values() if e.importance == EntityImportance.S]

        for s_rank in s_rank_entities:
            # 부모 생성 (주인공보다 이전 세대)
            parent1_birth = s_rank.birth_year - 20
            parent2_birth = s_rank.birth_year - 20

            # 부모들을 Entity로 추가
            parent1 = self._create_entity(
                name=f"{s_rank.name}의_부",
                birth_year=parent1_birth,
                gender="male",
                importance=EntityImportance.A,
                occupation="지주"
            )
            parent1.death_year = s_rank.birth_year - 5

            parent2 = self._create_entity(
                name=f"{s_rank.name}의_모",
                birth_year=parent2_birth,
                gender="female",
                importance=EntityImportance.A,
                occupation="가사"
            )

            entities[parent1.id] = parent1
            entities[parent2.id] = parent2

            logger.debug(f"Created genealogy for {s_rank.name}")

    def _save_configuration(self, config: SimulationConfig,
                          user_config: Dict[str, Any]) -> None:
        """설정 저장"""
        config_path = self.simulation_dir / "config" / "simulation_config.json"
        config_path.parent.mkdir(parents=True, exist_ok=True)

        config_data = {
            'config': asdict(config),
            'user_input': user_config,
            'created_at': config.created_at
        }

        with open(config_path, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, ensure_ascii=False, indent=2, default=str)

        logger.info(f"Configuration saved to {config_path}")

    def _generate_unique_name(self, gender: str, used_names: set) -> str:
        """고유한 한국식 이름 생성"""
        while True:
            last_name = random.choice(LAST_NAMES)
            first_name = random.choice(FIRST_NAMES[gender])
            full_name = f"{last_name}{first_name}"
            if full_name not in used_names:
                used_names.add(full_name)
                return full_name

    def _get_random_traits(self) -> List[str]:
        """랜덤 성격 특성"""
        all_traits = [
            "진취적", "신중함", "낙관적", "비관적",
            "사교적", "내향적", "강인함", "연약함",
            "정직함", "교활함", "자비심", "냉정함",
            "용감함", "겁쟁이", "차분함", "성급함"
        ]
        return random.sample(all_traits, 3)

    def _get_random_values(self) -> List[str]:
        """랜덤 가치관"""
        all_values = [
            "가족", "명예", "자유", "정의", "부", "권력",
            "지식", "사랑", "신앙", "충성", "예술", "모험"
        ]
        return random.sample(all_values, 2)

    def _get_random_fears(self) -> List[str]:
        """랜덤 공포"""
        all_fears = [
            "빈곤", "죽음", "배신", "실패", "질병",
            "고독", "전쟁", "저주", "무지", "무력함"
        ]
        return random.sample(all_fears, 2)

    def _get_random_desires(self) -> List[str]:
        """랜덤 욕망"""
        all_desires = [
            "성공", "사랑", "힘", "지혜", "명성",
            "부귀", "평화", "모험", "구원", "불멸성"
        ]
        return random.sample(all_desires, 2)

    def _get_random_emotional_state(self) -> str:
        """랜덤 감정 상태"""
        emotions = [
            "희망찬", "불안한", "행복한", "슬픈", "화난",
            "차분한", "흥분한", "무관심한", "열정적인", "냉소적인"
        ]
        return random.choice(emotions)

    def _get_random_occupation(self) -> str:
        """랜덤 직업"""
        return random.choice(OCCUPATIONS)

    def load_from_checkpoint(self, checkpoint_path: str) -> Dict[str, Any]:
        """체크포인트에서 로드"""
        logger.info(f"Loading from checkpoint: {checkpoint_path}")

        snapshot = self.disk_io_manager.load_checkpoint(checkpoint_path)

        if not snapshot:
            logger.error("Failed to load checkpoint")
            return None

        # Entity들 로드
        entities = {}
        entity_ids = self.disk_io_manager.list_entities()

        for entity_id in entity_ids:
            entity_data = self.disk_io_manager.load_entity(entity_id)
            if entity_data:
                # Entity 재구성 (프로토타입: 간단한 변환)
                entities[entity_id] = entity_data

        return {
            'snapshot': snapshot,
            'entities': entities,
            'current_turn': snapshot.get('turn_number'),
            'current_year': snapshot.get('timestamp', {}).get('year')
        }


class InteractiveInitializer:
    """사용자와 상호작용하는 초기화"""

    def __init__(self):
        self.config = {}

    def prompt_user(self) -> Dict[str, Any]:
        """사용자에게 설정 입력받기"""
        print("\n=== 인과추론 시뮬레이션 엔진 초기화 ===\n")

        # 기본 설정
        self.config['start_year'] = int(input("시작 연도 (기본: 1900): ") or 1900)
        self.config['end_year'] = int(input("종료 연도 (기본: 2000): ") or 2000)

        # 인구
        self.config['initial_population'] = int(input("초기 인구 (기본: 100): ") or 100)
        self.config['target_population'] = int(input("목표 인구 (기본: 1000): ") or 1000)

        # 지리/문화
        self.config['location_description'] = input("지리적 배경 (기본: 마을): ") or "마을"
        self.config['cultural_context'] = input("시대적 배경: ") or "근대 전환기"

        # 주인공 설정
        print("\n=== 주인공 설정 ===")
        self.config['protagonist_name'] = input("주인공 이름: ") or "주인공"
        self.config['protagonist_birth_year'] = int(input("주인공 출생년도 (기본: 1981): ") or 1981)
        self.config['protagonist_gender'] = input("주인공 성별 (M/F, 기본: M): ") or "male"
        if self.config['protagonist_gender'].upper() == 'F':
            self.config['protagonist_gender'] = "female"
        else:
            self.config['protagonist_gender'] = "male"

        self.config['protagonist_background'] = input("주인공 배경: ") or "평민"

        # 실행 설정
        self.config['turns_per_year'] = int(input("연당 Turn 수 (기본: 4): ") or 4)

        return self.config
