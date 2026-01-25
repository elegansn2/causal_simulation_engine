"""
엔티티 스토리 추출 및 소설 형식으로 변환
"""

import json
from pathlib import Path
from collections import defaultdict
import sys

def safe_print(text: str) -> None:
    """UTF-8 인코딩 오류 방지 출력"""
    try:
        print(text)
    except UnicodeEncodeError:
        encoded = text.encode('ascii', errors='replace').decode('ascii')
        print(encoded)
    except Exception:
        pass

def extract_stories():
    sim_dir = Path("simulations/parallel_demo_20251228_010522/turns")
    turn_files = sorted(sim_dir.glob("turn_*.json"))

    # 엔티티별 데이터 수집
    entities_data = defaultdict(lambda: {
        'name': '',
        'info': {},
        'timeline': []
    })

    for turn_file in turn_files:
        with open(turn_file, 'r', encoding='utf-8') as f:
            turn_data = json.load(f)

        turn_num = turn_data['turn_number']
        year = turn_data['timestamp']['year']

        # 각 엔티티의 상태 수집
        for entity_id, entity in turn_data['entities'].items():
            if not entities_data[entity_id]['name']:
                entities_data[entity_id]['name'] = entity['name']
                entities_data[entity_id]['info'] = {
                    'birth_year': entity['birth_year'],
                    'gender': entity['gender'],
                    'ethnicity': entity['ethnicity'],
                    'importance': entity['importance'],
                    'personality': entity['personality']
                }

            # 상태 이력 추가
            if 'state_history' in entity and str(turn_num) in entity['state_history']:
                state = entity['state_history'][str(turn_num)]
                entities_data[entity_id]['timeline'].append({
                    'turn': turn_num,
                    'year': year,
                    'state': state
                })

    # S-Rank 엔티티만 필터링
    s_rank_entities = {
        eid: data for eid, data in entities_data.items()
        if data['info'].get('importance') == 'S'
    }

    # 처음 2개 S-Rank 엔티티 선택
    top_entities = list(s_rank_entities.items())[:2]

    return top_entities

def format_as_novel(entity_id, entity_data):
    """엔티티 데이터를 소설 형식으로 변환"""

    name = entity_data['name']
    info = entity_data['info']
    timeline = entity_data['timeline']

    # 성격 정보
    personality = info['personality']
    traits = ', '.join(personality['traits'])
    values = ', '.join(personality['values'])
    fears = ', '.join(personality['fears'])
    desires = ', '.join(personality['desires'])

    birth_year = info['birth_year']
    gender = "남성" if info['gender'] == 'male' else "여성"

    novel = []
    novel.append("=" * 80)
    novel.append(f"【 {name}의 이야기 】")
    novel.append("=" * 80)
    novel.append("")

    # 프롤로그
    novel.append(f"{name}은(는) {birth_year}년에 태어난 {gender}이다.")
    novel.append(f"성격: {traits}")
    novel.append(f"가치관: {values}")
    novel.append(f"두려움: {fears}")
    novel.append(f"욕망: {desires}")
    novel.append("")
    novel.append("-" * 80)
    novel.append("")

    # 타임라인 서술
    for entry in timeline:
        year = entry['year']
        age = year - birth_year
        state = entry['state']

        novel.append(f"【 {year}년, {age}세 】")
        novel.append("")

        # 상태 변화 서술
        if state['location'] != 'unknown':
            novel.append(f"{name}은(는) {state['location']}에 거주하고 있었다.")

        if state['occupation']:
            novel.append(f"직업: {state['occupation']}")

        # 감정 상태
        emotional_state = state['emotional_state']
        if emotional_state != 'neutral':
            novel.append(f"마음 속 깊은 곳에서 {emotional_state}을(를) 느끼고 있었다.")

        # 목표
        if state['current_goals']:
            novel.append(f"이 시기 {name}의 목표:")
            for goal in state['current_goals']:
                novel.append(f"  • {goal}")

        # 갈등
        if state['active_conflicts']:
            novel.append(f"직면한 갈등:")
            for conflict in state['active_conflicts']:
                novel.append(f"  • {conflict}")

        novel.append("")

    novel.append("=" * 80)
    novel.append("")

    return '\n'.join(novel)

if __name__ == '__main__':
    safe_print("엔티티 스토리 추출 중...")
    safe_print("")

    entities = extract_stories()

    safe_print(f"총 {len(entities)}개의 주요 인물 스토리 발견")
    safe_print("")

    for i, (entity_id, entity_data) in enumerate(entities, 1):
        safe_print(f"\n{'='*80}")
        safe_print(f"엔티티 {i}")
        safe_print(f"{'='*80}\n")

        story = format_as_novel(entity_id, entity_data)
        safe_print(story)

        # 파일로도 저장
        output_file = f"entity_{i}_story.txt"
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(story)
        safe_print(f"[OK] 저장됨: {output_file}")
