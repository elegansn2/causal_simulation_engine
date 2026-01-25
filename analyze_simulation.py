"""
시뮬레이션 결과 분석 스크립트
최근 실행된 시뮬레이션에 대한 종합 리포트 및 Entity Lineage Life Story 생성
"""

import json
import sys
import io
from pathlib import Path
from datetime import datetime

# UTF-8 인코딩 설정
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

def load_json_safe(file_path):
    """JSON 파일 안전하게 로드"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading {file_path}: {e}")
        return None

def analyze_simulation(sim_dir):
    """시뮬레이션 분석"""
    sim_path = Path(sim_dir)

    print("=" * 80)
    print("인과추론 시뮬레이션 엔진 - 종합 분석 리포트")
    print("=" * 80)
    print(f"\n시뮬레이션 디렉토리: {sim_path.name}\n")

    # 1. 설정 정보 로드
    config_file = sim_path / 'config' / 'simulation_config.json'
    config = load_json_safe(config_file)

    if config:
        cfg = config.get('config', {})
        print("📋 시뮬레이션 설정")
        print("-" * 80)
        print(f"시뮬레이션 ID: {cfg.get('simulation_id')}")
        print(f"기간: {cfg.get('start_year')} ~ {cfg.get('end_year')}")
        print(f"초기 인구: {cfg.get('initial_population')}")
        print(f"목표 인구: {cfg.get('target_population')}")
        print(f"장소: {cfg.get('location_description')}")
        print(f"문화 맥락: {cfg.get('cultural_context')}")
        print(f"주인공: {cfg.get('protagonist_name')} (출생: {cfg.get('protagonist_birth_year')})")
        print(f"연간 턴 수: {cfg.get('turns_per_year')}")
        print(f"LLM 온도: {cfg.get('llm_temperature')}")
        print(f"생성 시각: {cfg.get('created_at')}")
        print()

    # 2. Turn 파일 분석
    turns_dir = sim_path / 'turns'
    turn_files = sorted(turns_dir.glob('turn_*.json'))

    print(f"📊 실행 통계")
    print("-" * 80)
    print(f"총 실행 Turn 수: {len(turn_files)}")

    if turn_files:
        # 첫 번째와 마지막 Turn 로드
        first_turn = load_json_safe(turn_files[0])
        last_turn = load_json_safe(turn_files[-1])

        if first_turn and last_turn:
            print(f"시작 Turn: {first_turn.get('turn_number')} (Year {first_turn.get('timestamp', {}).get('year')})")
            print(f"마지막 Turn: {last_turn.get('turn_number')} (Year {last_turn.get('timestamp', {}).get('year')})")

            # World State 변화
            if 'world_state' in first_turn and 'world_state' in last_turn:
                ws_first = first_turn['world_state']
                ws_last = last_turn['world_state']

                print(f"\n🌍 World State 변화")
                print(f"  인구: {ws_first.get('population', 0)} → {ws_last.get('population', 0)}")
                print(f"  총 부: {ws_first.get('total_wealth', 0):.2f} → {ws_last.get('total_wealth', 0):.2f}")
                print(f"  사회 긴장: {ws_first.get('social_tension', 0):.2f} → {ws_last.get('social_tension', 0):.2f}")
                print(f"  안정성: {ws_first.get('stability_index', 0):.2f} → {ws_last.get('stability_index', 0):.2f}")

            # 이벤트 통계
            total_events = sum(len(load_json_safe(tf).get('events', [])) for tf in turn_files)
            print(f"\n📝 이벤트 통계")
            print(f"  총 생성 이벤트: {total_events}")
            print(f"  Turn당 평균: {total_events / len(turn_files):.1f}")

    print()

    # 3. Entity 분석
    entities_dir = sim_path / 'entities'
    entity_counts = {}
    all_entities = []

    for rank in ['s_rank', 'a_rank', 'b_rank', 'c_rank']:
        rank_dir = entities_dir / rank
        if rank_dir.exists():
            entity_files = list(rank_dir.glob('*.json'))
            entity_counts[rank.upper().replace('_RANK', '')] = len(entity_files)

            # Entity 정보 수집
            for ef in entity_files:
                entity = load_json_safe(ef)
                if entity:
                    all_entities.append(entity)

    print(f"👥 Entity 통계")
    print("-" * 80)
    print(f"총 Entity 수: {sum(entity_counts.values())}")
    for rank, count in entity_counts.items():
        print(f"  {rank} Rank: {count}")

    # 생존 분석
    if last_turn:
        current_year = last_turn.get('timestamp', {}).get('year', 0)
        living = [e for e in all_entities if e.get('death_year') is None or e.get('death_year') > current_year]
        dead = [e for e in all_entities if e.get('death_year') and e.get('death_year') <= current_year]

        print(f"\n생존 현황 (Year {current_year}):")
        print(f"  생존: {len(living)}")
        print(f"  사망: {len(dead)}")

    print()

    # 4. Checkpoint 정보
    checkpoints_dir = sim_path / 'checkpoints'
    if checkpoints_dir.exists():
        checkpoints = sorted(checkpoints_dir.glob('checkpoint_*'))
        print(f"💾 체크포인트")
        print("-" * 80)
        print(f"총 체크포인트 수: {len(checkpoints)}")

        for cp in checkpoints[:3]:  # 최근 3개만
            meta_file = cp / 'meta.json'
            if meta_file.exists():
                meta = load_json_safe(meta_file)
                if meta:
                    print(f"  {cp.name}: Turn {meta.get('turn_number')}, Year {meta.get('year')}, {meta.get('entity_count')} entities")

    print()

    return all_entities, config, last_turn

def generate_entity_lineage_story(entities, config):
    """Entity Lineage Life Story 생성"""
    print("\n" + "=" * 80)
    print("Entity Lineage & Life Story")
    print("=" * 80)

    # S-rank 주인공 찾기
    cfg = config.get('config', {})
    protagonist_name = cfg.get('protagonist_name', '김철수')

    # 주인공 찾기
    protagonist = None
    for e in entities:
        if e.get('name') == protagonist_name and e.get('importance') == 'S':
            protagonist = e
            break

    # 주인공이 없으면 첫 번째 S-rank 선택
    if not protagonist:
        for e in entities:
            if e.get('importance') == 'S' and e.get('birth_year', 9999) < 1900:
                protagonist = e
                break

    if not protagonist:
        protagonist = entities[0] if entities else None

    if not protagonist:
        print("❌ 분석할 Entity가 없습니다.")
        return

    print(f"\n주인공: {protagonist.get('name', 'Unknown')}")
    print("-" * 80)

    # 기본 정보
    print(f"📇 기본 정보")
    print(f"  ID: {protagonist.get('id')}")
    print(f"  이름: {protagonist.get('name')}")
    print(f"  출생: {protagonist.get('birth_year')}")
    print(f"  사망: {protagonist.get('death_year', '생존 중')}")
    print(f"  성별: {protagonist.get('gender')}")
    print(f"  민족: {protagonist.get('ethnicity')}")
    print(f"  중요도: {protagonist.get('importance')}")

    # 성격
    personality = protagonist.get('personality', {})
    print(f"\n🧠 성격")
    print(f"  특성: {', '.join(personality.get('traits', []))}")
    print(f"  가치관: {', '.join(personality.get('values', []))}")
    print(f"  두려움: {', '.join(personality.get('fears', []))}")
    print(f"  욕망: {', '.join(personality.get('desires', []))}")

    # State 변화
    state_history = protagonist.get('state_history', {})
    if state_history:
        print(f"\n📈 상태 변화 ({len(state_history)} turns)")

        # 첫 번째와 마지막 상태
        turns = sorted([int(k) for k in state_history.keys()])
        if turns:
            first_state = state_history[str(turns[0])]
            last_state = state_history[str(turns[-1])]

            print(f"  Turn {turns[0]} → Turn {turns[-1]}")
            print(f"    위치: {first_state.get('location', 'Unknown')} → {last_state.get('location', 'Unknown')}")
            print(f"    건강: {first_state.get('health', 0):.2f} → {last_state.get('health', 0):.2f}")
            print(f"    부: {first_state.get('wealth', 0):.2f} → {last_state.get('wealth', 0):.2f}")
            print(f"    사회적 지위: {first_state.get('social_status', 0):.2f} → {last_state.get('social_status', 0):.2f}")
            print(f"    직업: {first_state.get('occupation', 'None')} → {last_state.get('occupation', 'None')}")
            print(f"    감정 상태: {first_state.get('emotional_state', 'Unknown')} → {last_state.get('emotional_state', 'Unknown')}")

    # Life Events
    life_events = protagonist.get('life_events', [])
    print(f"\n📖 주요 생애 사건 ({len(life_events)}개)")
    if life_events:
        for i, event in enumerate(life_events[:10]):  # 최대 10개만
            print(f"  {i+1}. {event}")
    else:
        print("  (아직 기록된 생애 사건이 없습니다)")

    # Relationships
    relationships = protagonist.get('relationships', {})
    if relationships:
        print(f"\n👫 관계")
        for rel_id, rel_type in list(relationships.items())[:5]:
            print(f"  {rel_id[:8]}... : {rel_type}")

    print()

def main():
    # 최신 시뮬레이션 디렉토리 찾기
    simulations_dir = Path('./simulations')

    if len(sys.argv) > 1:
        sim_dir = Path(sys.argv[1])
    else:
        # 가장 최근 시뮬레이션 선택
        sims = sorted(simulations_dir.glob('simulation_*'), reverse=True)
        if not sims:
            print("시뮬레이션을 찾을 수 없습니다.")
            sys.exit(1)
        sim_dir = sims[0]

    print(f"\n분석 대상: {sim_dir}\n")

    # 분석 실행
    entities, config, last_turn = analyze_simulation(sim_dir)

    # Lineage & Life Story 생성
    if entities and config:
        generate_entity_lineage_story(entities, config)

    print("\n" + "=" * 80)
    print("리포트 생성 완료")
    print("=" * 80)

if __name__ == '__main__':
    main()
