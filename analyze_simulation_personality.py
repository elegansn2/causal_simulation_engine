#!/usr/bin/env python3
"""
시뮬레이션 엔티티 성격 분석 스크립트
각 엔티티의 성격, 욕망, 두려움을 분석하여 가장 드라마틱한 잠재력을 가진 인물을 찾는다.
"""

import json
from pathlib import Path
from collections import defaultdict
import statistics

def load_entity(entity_file):
    """엔티티 JSON 파일 로드"""
    with open(entity_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def calculate_drama_potential(entity_data):
    """엔티티의 "드라마 잠재력" 점수를 계산 - 성격에 기반"""
    potential_score = 0
    analysis = []

    personality = entity_data.get('personality', {})
    traits = personality.get('traits', [])
    values = personality.get('values', [])
    fears = personality.get('fears', [])
    desires = personality.get('desires', [])

    # 모순된 특성 (내적 갈등 요소) - 매우 드라마틱
    contradictory_pairs = [
        ('성급함', '냉정함'),
        ('연약함', '주도적'),
        ('비관적', '진취적'),
        ('내향적', '사교적'),
    ]

    for pair in contradictory_pairs:
        if pair[0] in traits and pair[1] in traits:
            potential_score += 5
            analysis.append(f"내적 갈등: {pair[0]} vs {pair[1]}")

    # 욕망과 두려움의 충돌 - 드라마틱
    desire_fear_conflicts = [
        ('부귀', '무력함'),
        ('위대함', '실패'),
        ('사랑', '고독'),
        ('지혜', '무지'),
        ('평화', '죽음'),
        ('성공', '무력함'),
        ('자유', '저주'),
    ]

    for d, f in desire_fear_conflicts:
        if d in desires and f in fears:
            potential_score += 4
            analysis.append(f"욕망-두려움 충돌: '{d}'에 대한 욕망 vs '{f}'에 대한 두려움")

    # 불안정한 가치관 - 갈등의 원천
    conflicting_values = [
        ('자유', '신앙'),
        ('예술', '정의'),
        ('지식', '사랑'),
    ]

    for v1, v2 in conflicting_values:
        if v1 in values and v2 in values:
            potential_score += 3
            analysis.append(f"가치관 충돌: {v1} vs {v2}")

    # 위험한 특성 - 문제를 야기할 수 있는 특질
    risky_traits = {
        '성급함': 3,
        '도전적': 2,
        '교활함': 2,
        '냉정함': 1,
        '비관적': 2,
    }

    for trait, points in risky_traits.items():
        if trait in traits:
            potential_score += points
            analysis.append(f"위험한 특질: {trait}")

    # 강한 욕망 - 추진력
    strong_desire_words = ['위대함', '부귀', '성공', '사랑', '평화', '변화', '지혜']
    for desire in desires:
        if desire in strong_desire_words:
            potential_score += 2
            analysis.append(f"강한 욕망: {desire}")

    # S랭크 - 매우 드라마틱한 인물
    if entity_data.get('importance') == 'S':
        potential_score += 3
        analysis.append(f"S-Rank: 극도로 중요한 인물")

    return potential_score, analysis

def analyze_simulation(sim_dir):
    """시뮬레이션 분석"""
    entities_dir = sim_dir / 'entities'
    results = []

    # 모든 엔티티 파일 로드
    for rank_dir in ['s_rank', 'a_rank', 'b_rank']:
        rank_path = entities_dir / rank_dir
        if not rank_path.exists():
            continue

        for entity_file in rank_path.glob('*.json'):
            try:
                entity = load_entity(entity_file)
                drama_potential, analysis = calculate_drama_potential(entity)

                # 초기 상태 정보
                if entity.get('state_history'):
                    states = entity['state_history']
                    initial_state = states.get('0', {})

                    results.append({
                        'name': entity.get('name', 'Unknown'),
                        'id': entity.get('id'),
                        'rank': rank_dir.replace('_rank', '').upper(),
                        'birth_year': entity.get('birth_year'),
                        'importance': entity.get('importance'),
                        'entity_type': entity.get('entity_type'),
                        'drama_potential': drama_potential,
                        'analysis': analysis,
                        'personality': entity.get('personality', {}),
                        'initial_state': initial_state,
                    })
            except Exception as e:
                print(f"Error loading {entity_file}: {e}")

    # 드라마 잠재력으로 정렬
    results.sort(key=lambda x: x['drama_potential'], reverse=True)
    return results

def create_story(entity):
    """엔티티의 잠재적 스토리 만들기"""
    personality = entity['personality']
    traits = personality.get('traits', [])
    values = personality.get('values', [])
    fears = personality.get('fears', [])
    desires = personality.get('desires', [])

    # 성격에 기반한 스토리 생성
    story = f"\n【{entity['name']}의 인생 스토리 - 잠재적 극적 시나리오】\n"
    story += f"\n성격: {', '.join(traits)}\n"
    story += f"가치관: {', '.join(values)}\n"
    story += f"욕망: {', '.join(desires)}\n"
    story += f"두려움: {', '.join(fears)}\n"

    # 시나리오 구성
    if '성급함' in traits and '냉정함' in traits:
        story += "\n⚡ 극적 시나리오: 순간적 결단으로 인한 파국적 결과\n"
        story += f"{entity['name']}는 순간의 충동으로 큰 결정을 내린다. 이성적 판단은 뒤따른다.\n"
        if '부귀' in desires:
            story += "부를 원하는 욕망이 성급함으로 발현되면, 무모한 투자나 사기에 빠질 가능성이 높다.\n"

    if '도전적' in traits and '실패' in fears:
        story += "\n⚡ 극적 시나리오: 도전과 좌절의 반복\n"
        story += f"{entity['name']}는 계속 새로운 것에 도전하지만, 실패에 대한 두려움이 내적 갈등을 야기한다.\n"
        story += "성공을 향한 집착과 실패의 공포 사이에서 심리적 위기를 겪을 수 있다.\n"

    if '교활함' in traits and '신앙' in values:
        story += "\n⚡ 극적 시나리오: 도덕적 타협의 비극\n"
        story += f"{entity['name']}는 영리함으로 이득을 취하려 하지만, 신앙심이 양심의 가책을 준다.\n"
        story += "자신의 교활함으로 인한 죄책감과 영혼의 구원 사이에서 고민한다.\n"

    if '자유' in values and '신앙' in values:
        story += "\n⚡ 극적 시나리오: 신념의 충돌\n"
        story += f"{entity['name']}는 자유와 신앙이라는 상충하는 가치관 사이에서 길을 잃는다.\n"
        story += "규칙과 자유, 순종과 반항 사이에서 인생의 방향을 결정해야 한다.\n"

    return story

def format_detailed_result(result, index):
    """상세 결과 포맷팅"""
    output = f"\n{'='*75}\n"
    output += f"🎭 TOP {index}: {result['name']} ({result['rank']} Rank - {result['importance']} 중요도)\n"
    output += f"{'='*75}\n"
    output += f"드라마 잠재력 점수: {result['drama_potential']}\n"
    output += f"태어난 해: {result['birth_year']}\n"
    output += f"엔티티 유형: {result['entity_type']}\n"

    personality = result['personality']
    output += f"\n【성격 프로필】\n"
    output += f"✦ 특성: {', '.join(personality.get('traits', []))}\n"
    output += f"✦ 가치관: {', '.join(personality.get('values', []))}\n"
    output += f"✦ 욕망: {', '.join(personality.get('desires', []))}\n"
    output += f"✦ 두려움: {', '.join(personality.get('fears', []))}\n"

    output += f"\n【드라마 분석】\n"
    for analysis in result['analysis']:
        output += f"• {analysis}\n"

    output += create_story(result)

    return output

def print_summary(results):
    """분석 요약"""
    print("\n" + "="*75)
    print("📊 5턴 시뮬레이션 엔티티 성격 분석 결과")
    print("="*75)

    print(f"총 엔티티 수: {len(results)}")

    # 랭크별 통계
    rank_counts = defaultdict(int)
    for r in results:
        rank_counts[r['rank']] += 1

    print("\n랭크별 엔티티 분포:")
    for rank in ['S', 'A', 'B']:
        if rank in rank_counts:
            print(f"  {rank} Rank: {rank_counts[rank]}명")

    # 드라마 잠재력 통계
    scores = [r['drama_potential'] for r in results]
    if scores:
        print(f"\n드라마 잠재력 점수 통계:")
        print(f"  최고: {max(scores)}")
        print(f"  최저: {min(scores)}")
        print(f"  평균: {statistics.mean(scores):.2f}")
        print(f"  중앙값: {statistics.median(scores):.2f}")

    # 상위 10명
    print(f"\n🏅 드라마 잠재력 상위 10명:")
    for i, result in enumerate(results[:10], 1):
        print(f"  {i:2d}. {result['name']:<10} ({result['rank']} Rank) - {result['drama_potential']:2d} 점")

if __name__ == '__main__':
    sim_dir = Path('/home/sbs/apps/claude/projects/causal_simulation_engine/simulations/simulation_20251226_225921')

    print("시뮬레이션 엔티티 성격 분석 중...")
    results = analyze_simulation(sim_dir)

    # 요약 출력
    print_summary(results)

    # 상위 5명의 상세 정보 출력
    print("\n" + "="*75)
    print("🎭 가장 드라마틱한 잠재력을 가진 TOP 5 엔티티")
    print("="*75)

    for i, result in enumerate(results[:5], 1):
        print(format_detailed_result(result, i))

    # 결과를 JSON으로 저장
    output_file = sim_dir / 'personality_analysis_results.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        # JSON 직렬화를 위해 analysis 리스트는 유지
        json_results = []
        for r in results:
            json_results.append({
                'name': r['name'],
                'rank': r['rank'],
                'importance': r['importance'],
                'drama_potential': r['drama_potential'],
                'birth_year': r['birth_year'],
                'entity_type': r['entity_type'],
                'personality': r['personality'],
                'analysis_points': r['analysis'],
            })
        json.dump(json_results, f, ensure_ascii=False, indent=2)

    print(f"\n분석 결과를 저장했습니다: {output_file}")
