"""
Protagonist Narrative Generator
기존 시뮬레이션 결과에서 주인공(S급 인물)의 서사를 생성하고 출력하는 스크립트
"""

import logging
import sys
import json
from pathlib import Path
from dataclasses import asdict

from core.schemas import Entity, EntityImportance, Personality, EntityState
from infrastructure.protagonist_narrator import ProtagonistNarrator

# 로깅 설정
logging.basicConfig(level=logging.INFO, format='%(message)s')
logger = logging.getLogger(__name__)

def load_entity_from_json(file_path: Path) -> Entity:
    """JSON 파일에서 Entity 로드"""
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Personality 객체 복원
    personality_data = data.get('personality', {})
    personality = Personality(
        traits=personality_data.get('traits', []),
        values=personality_data.get('values', []),
        fears=personality_data.get('fears', []),
        desires=personality_data.get('desires', []),
        temperament=personality_data.get('temperament', '')
    )

    # Entity 객체 생성
    entity = Entity(
        id=data.get('id', ''),
        name=data.get('name', ''),
        birth_year=data.get('birth_year', 0),
        death_year=data.get('death_year'),
        gender=data.get('gender', 'unknown'),
        ethnicity=data.get('ethnicity', 'unknown'),
        importance=EntityImportance(data.get('importance', 'C')),
        personality=personality,
        created_at_turn=data.get('created_at_turn', 0),
        created_at_year=data.get('created_at_year', 0)
    )

    # State History 복원
    state_history = data.get('state_history', {})
    for turn, state_data in state_history.items():
        state = EntityState(
            entity_id=state_data.get('entity_id', ''),
            as_of_turn=state_data.get('as_of_turn', 0),
            location=state_data.get('location', ''),
            is_alive=state_data.get('is_alive', True),
            health=state_data.get('health', 0.0),
            age=state_data.get('age', 0),
            wealth=state_data.get('wealth', 0.0),
            social_status=state_data.get('social_status', 0.0),
            occupation=state_data.get('occupation'),
            emotional_state=state_data.get('emotional_state', ''),
            current_goals=state_data.get('current_goals', []),
            active_conflicts=state_data.get('active_conflicts', [])
        )
        entity.state_history[int(turn)] = state

    # Life Events 복원
    entity.life_events = data.get('life_events', [])

    return entity

def main():
    # 최신 시뮬레이션 디렉토리 자동 탐지
    sim_dir = sorted(Path("simulations").glob("simulation_*"))[-1]
    logger.info(f"Using latest simulation: {sim_dir}")

    s_rank_dir = sim_dir / "entities" / "s_rank"

    if not s_rank_dir.exists():
        logger.error(f"S-rank directory not found: {s_rank_dir}")
        return

    # S급 인물(주인공 후보) 찾기
    protagonists = list(s_rank_dir.glob("*.json"))

    if not protagonists:
        logger.error("No S-rank entities found.")
        return

    logger.info(f"Found {len(protagonists)} potential protagonists.")

    # 김철수 찾기 (우선순위)
    target_protagonist = None
    for p_path in protagonists:
        with open(p_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            if data.get('name') == '김철수':
                target_protagonist = p_path
                break

    # 김철수가 없으면 첫 번째 S급 인물 선택
    if not target_protagonist:
        target_protagonist = protagonists[0]

    logger.info(f"Generating narrative for: {target_protagonist.name}")

    entity = load_entity_from_json(target_protagonist)

    # 설정 로드 (간소화)
    config = {
        'start_year': 1900,
        'turns_per_year': 4,
        'protagonist_background': '평민'
    }

    narrator = ProtagonistNarrator(entity, config)
    narrative = narrator.generate_narrative()

    print("\n" + narrative + "\n")

    # 파일 저장
    output_dir = sim_dir / "protagonist"
    saved_path = narrator.save_narrative(output_dir)
    logger.info(f"Narrative saved to: {saved_path}")

if __name__ == "__main__":
    main()
