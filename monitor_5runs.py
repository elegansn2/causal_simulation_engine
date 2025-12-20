#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
5회 실행 모니터링 스크립트
각 실행의 핵심 데이터를 추적하고 통계를 수집
"""

import subprocess
import json
import time
from pathlib import Path
from datetime import datetime
import statistics
import sys

# 한글 출력 지원
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def run_test():
    """단일 테스트 실행 후 결과 반환"""
    print(f"[{datetime.now().strftime('%H:%M:%S')}] 테스트 실행 중...", end=" ", flush=True)

    start_time = time.time()
    result = subprocess.run(
        ['python', 'test_5turns.py'],
        cwd=r'C:\Users\sbs\GoogleDrive\causal_simulation_engine',
        capture_output=True,
        text=True,
        timeout=120
    )
    elapsed_time = time.time() - start_time

    print(f"✓ 완료 ({elapsed_time:.2f}초)")

    # 결과에서 핵심 정보 추출
    output = result.stderr + result.stdout

    # 시뮬레이션 디렉토리 찾기
    sim_dir = None
    for line in output.split('\n'):
        if 'test_5turns_' in line and 'simulations' in line:
            sim_dir = line.split(': ')[-1].strip()
            break

    return {
        'elapsed_time': elapsed_time,
        'success': result.returncode == 0,
        'sim_dir': sim_dir,
        'output_lines': len(output.split('\n'))
    }

def analyze_simulation(sim_dir):
    """시뮬레이션 결과 분석"""
    if not sim_dir:
        return None

    path = Path(sim_dir)
    if not path.exists():
        return None

    # Turn 파일 개수
    turn_files = list((path / 'turns').glob('*.json'))

    # Entity 파일 개수
    entity_files = list((path / 'entities').rglob('*.json'))

    # Protagonist 파일 확인
    protagonist_files = list((path / 'protagonist').glob('*.txt'))

    # 전체 크기 계산
    total_size = sum(f.stat().st_size for f in path.rglob('*') if f.is_file()) / 1024 / 1024

    return {
        'turns': len(turn_files),
        'entities': len(entity_files),
        'protagonist_narratives': len(protagonist_files),
        'total_size_mb': round(total_size, 2),
        'sim_path': sim_dir
    }

def main():
    print("\n" + "=" * 100)
    print("5회 시뮬레이션 실행 모니터링")
    print("=" * 100 + "\n")

    results = []
    analyses = []

    for run_num in range(1, 6):
        print(f"\n【 RUN {run_num} / 5 】")
        print("-" * 60)

        try:
            test_result = run_test()
            results.append(test_result)

            # 결과 분석
            if test_result['sim_dir']:
                analysis = analyze_simulation(test_result['sim_dir'])
                analyses.append(analysis)

                if analysis:
                    print(f"  ✓ Turns: {analysis['turns']}")
                    print(f"  ✓ Entities: {analysis['entities']}")
                    print(f"  ✓ Protagonist Narratives: {analysis['protagonist_narratives']}")
                    print(f"  ✓ Total Size: {analysis['total_size_mb']} MB")
                    print(f"  📁 Location: {analysis['sim_path']}")

            # 다음 실행 전 짧은 대기
            if run_num < 5:
                time.sleep(1)

        except Exception as e:
            print(f"  ❌ 오류: {e}")
            results.append({'elapsed_time': None, 'success': False})

    # 최종 통계
    print("\n" + "=" * 100)
    print("【 최종 통계 】")
    print("=" * 100)

    successful_runs = [r for r in results if r['success']]
    execution_times = [r['elapsed_time'] for r in successful_runs if r['elapsed_time']]

    print(f"\n실행 성공: {len(successful_runs)}/5")
    print(f"평균 실행 시간: {statistics.mean(execution_times):.3f}초")
    print(f"최소 시간: {min(execution_times):.3f}초")
    print(f"최대 시간: {max(execution_times):.3f}초")
    print(f"표준편차: {statistics.stdev(execution_times):.3f}초" if len(execution_times) > 1 else "")

    # 데이터 일관성 확인
    if analyses:
        turns_counts = [a['turns'] for a in analyses if a]
        entities_counts = [a['entities'] for a in analyses if a]

        print(f"\n데이터 일관성:")
        print(f"  Turn 파일 개수: {turns_counts}")
        print(f"  Entity 파일 개수: {entities_counts}")
        print(f"  Turn 개수 일관성: {'✓' if len(set(turns_counts)) == 1 else '✗'}")
        print(f"  Entity 개수 일관성: {'✓' if len(set(entities_counts)) == 1 else '✗'}")

    print(f"\n총 소요 시간: {sum(execution_times):.2f}초")
    print(f"평균 실행 시간: {statistics.mean(execution_times):.2f}초")

    print("\n" + "=" * 100 + "\n")

if __name__ == '__main__':
    main()
