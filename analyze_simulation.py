#!/usr/bin/env python3
"""
시뮬레이션 결과 분석 스크립트
5턴 시뮬레이션의 엔티티 상태 변화를 분석하고 가장 극적인 인생을 산 사람을 찾는다.
"""

import json
from pathlib import Path
from collections import defaultdict
import statistics

def load_entity(entity_file):
    """엔티티 JSON 파일 로드"""
    with open(entity_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def calculate_drama_score(entity_data):
    """엔티티의 "극적" 점수를 계산"""
    if not entity_data.get('state_history') or len(entity_data['state_history']) < 2:
        return 0

    states = entity_data['state_history']
    turns = sorted([int(k) for k in states.keys()])

    if len(turns) < 2:
        return 0

    first_state = states[str(turns[0])]
    last_state = states[str(turns[-1])]

    drama_score = 0

    # 1. 위치 변화 (2점)
    if first_state.get('location') != last_state.get('location'):
        drama_score += 2
        if first_state.get('location') == 'unknown' or last_state.get('location') == 'unknown':
            drama_score += 1  # 미지의 장소로 이동하면 더 드라마틱

    # 2. 직업 변화 (3점)
    if first_state.get('occupation') != last_state.get('occupation'):
        drama_score += 3
        if first_state.get('occupation') is None and last_state.get('occupation') is not None:
            drama_score += 2  # 무직에서 직업을 얻으면 더 드라마틱

    # 3. 부의 변화 (3점)
    wealth_change = abs(last_state.get('wealth', 0) - first_state.get('wealth', 0))
    if wealth_change > 0.3:
        drama_score += 3
    elif wealth_change > 0.1:
        drama_score += 1

    # 4. 사회 지위 변화 (3점)
    status_change = abs(last_state.get('social_status', 0) - first_state.get('social_status', 0))
    if status_change > 0.3:
        drama_score += 3
    elif status_change > 0.1:
        drama_score += 1

    # 5. 정서 상태 변화 (2점)
    if first_state.get('emotional_state') != last_state.get('emotional_state'):
        if first_state.get('emotional_state') == 'neutral' or last_state.get('emotional_state') == 'neutral':
            drama_score += 1
        else:
            drama_score += 2

    # 6. 건강 상태 변화 (4점 - 매우 드라마틱)
    health_change = abs(last_state.get('health', 1) - first_state.get('health', 1))
    if health_change > 0.5:
        drama_score += 4
    elif health_change > 0:
        drama_score += 2

    # 7. 생사 관계 (5점 - 매우 매우 드라마틱)
    if not last_state.get('is_alive') and first_state.get('is_alive'):
        drama_score += 5

    # 8. 현재 목표의 변화 (2점)
    goals_changed = first_state.get('current_goals', []) != last_state.get('current_goals', [])
    if goals_changed:
        drama_score += 2
        if len(last_state.get('current_goals', [])) > len(first_state.get('current_goals', [])):
            drama_score += 1

    # 9. 갈등의 발생 (3점)
    conflicts_count = len(last_state.get('active_conflicts', []))
    if conflicts_count > 0:
        drama_score += min(3, conflicts_count)

    # 10. 비밀 (2점)
    secrets_count = len(last_state.get('secrets', []))
    if secrets_count > 0:
        drama_score += min(2, secrets_count)

    # 11. 관계 감정의 변화 (1점)
    if first_state.get('relationship_sentiments') != last_state.get('relationship_sentiments'):
        drama_score += 1

    return drama_score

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
                drama_score = calculate_drama_score(entity)

                # 상태 변화 정보 추출
                if entity.get('state_history'):
                    states = entity['state_history']
                    turns = sorted([int(k) for k in states.keys()])

                    if turns:
                        first_state = states[str(turns[0])]
                        last_state = states[str(turns[-1])]

                        results.append({
                            'name': entity.get('name', 'Unknown'),
                            'id': entity.get('id'),
                            'rank': rank_dir.replace('_rank', '').upper(),
                            'birth_year': entity.get('birth_year'),
                            'importance': entity.get('importance'),
                            'drama_score': drama_score,
                            'first_state': first_state,
                            'last_state': last_state,
                            'turns_count': len(turns),
                            'entity_type': entity.get('entity_type'),
                            'personality': entity.get('personality'),
                            'all_states': states
                        })
            except Exception as e:
                print(f"Error loading {entity_file}: {e}")

    # 드라마 점수로 정렬
    results.sort(key=lambda x: x['drama_score'], reverse=True)

    return results

def format_result(result, index):
    """결과 포맷팅"""
    output = f"\n{'='*70}\n"
    output += f"🎭 TOP {index}: {result['name']} ({result['rank']} Rank)\n"
    output += f"{'='*70}\n"
    output += f"드라마 점수: {result['drama_score']}\n"
    output += f"태어난 해: {result['birth_year']}\n"
    output += f"중요도: {result['importance']}\n"
    output += f"엔티티 유형: {result['entity_type']}\n"

    # 성격 특성
    if result.get('personality'):
        personality = result['personality']
        if personality.get('traits'):
            output += f"특성: {', '.join(personality['traits'])}\n"
        if personality.get('values'):
            output += f"가치관: {', '.join(personality['values'])}\n"
        if personality.get('desires'):
            output += f"욕망: {', '.join(personality['desires'])}\n"
        if personality.get('fears'):
            output += f"두려움: {', '.join(personality['fears'])}\n"

    output += f"\n--- 인생 변화 (Turn 0 → Turn 4) ---\n"

    first = result['first_state']
    last = result['last_state']

    # 주요 변화 표시
    output += f"\n📍 위치: {first.get('location', 'unknown')} → {last.get('location', 'unknown')}\n"

    output += f"💼 직업: {first.get('occupation') or '없음'} → {last.get('occupation') or '없음'}\n"

    output += f"💰 부의 정도: {first.get('wealth', 0):.2f} → {last.get('wealth', 0):.2f}\n"

    output += f"🏆 사회 지위: {first.get('social_status', 0):.2f} → {last.get('social_status', 0):.2f}\n"

    output += f"💓 정서 상태: {first.get('emotional_state', 'neutral')} → {last.get('emotional_state', 'neutral')}\n"

    output += f"🏥 건강: {first.get('health', 1):.2f} → {last.get('health', 1):.2f}\n"

    output += f"👁️ 나이: {first.get('age', '불명')} → {last.get('age', '불명')}\n"

    # 갈등 상황
    if last.get('active_conflicts'):
        output += f"⚔️ 현재 갈등: {', '.join(last['active_conflicts'])}\n"

    # 비밀
    if last.get('secrets'):
        output += f"🤐 비밀 ({len(last['secrets'])}개)\n"

    # 목표
    if last.get('current_goals'):
        output += f"🎯 현재 목표: {', '.join(last['current_goals'])}\n"

    return output

def print_summary(results):
    """분석 요약"""
    print("\n" + "="*70)
    print("📊 5턴 시뮬레이션 분석 결과")
    print("="*70)

    print(f"총 엔티티 수: {len(results)}")

    # 랭크별 통계
    rank_counts = defaultdict(int)
    for r in results:
        rank_counts[r['rank']] += 1

    print("\n랭크별 엔티티:")
    for rank in ['S', 'A', 'B']:
        if rank in rank_counts:
            print(f"  {rank} Rank: {rank_counts[rank]}명")

    # 드라마 점수 통계
    scores = [r['drama_score'] for r in results]
    if scores:
        print(f"\n드라마 점수 통계:")
        print(f"  최고: {max(scores)}")
        print(f"  최저: {min(scores)}")
        print(f"  평균: {statistics.mean(scores):.2f}")
        print(f"  중앙값: {statistics.median(scores):.2f}")

    # 상위 10명
    print(f"\n🏅 상위 10명 (드라마 점수):")
    for i, result in enumerate(results[:10], 1):
        print(f"  {i}. {result['name']} ({result['rank']} Rank) - {result['drama_score']} 점")

if __name__ == '__main__':
    sim_dir = Path('/home/sbs/apps/claude/projects/causal_simulation_engine/simulations/simulation_20251226_225921')

    print("시뮬레이션 분석 중...")
    results = analyze_simulation(sim_dir)

    # 요약 출력
    print_summary(results)

    # 상위 5명의 상세 정보 출력
    print("\n" + "="*70)
    print("🎭 가장 극적인 인생 TOP 5")
    print("="*70)

    for i, result in enumerate(results[:5], 1):
        print(format_result(result, i))

    # 결과를 JSON으로 저장
    output_file = sim_dir / 'analysis_results.json'
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"\n분석 결과를 저장했습니다: {output_file}")
