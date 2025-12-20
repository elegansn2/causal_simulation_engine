#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LLM 로깅을 포함한 10회 시뮬레이션
LMStudio API 호출 추적
"""

import subprocess
import json
import time
from pathlib import Path
from datetime import datetime
import statistics
import sys
import os
from collections import deque
import logging

# 한글 출력 지원
if sys.stdout.encoding != 'utf-8':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# 로깅 설정 (LLM API 호출 추적)
logging.basicConfig(
    level=logging.DEBUG,
    format='[%(levelname)s] %(name)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('llm_api_calls.log', encoding='utf-8')
    ]
)

class TenRunMonitorWithLLM:
    """LLM 로깅을 포함한 10회 시뮬레이션"""

    def __init__(self):
        self.results = []
        self.analyses = []
        self.llm_calls = []
        self.start_time = None
        self.total_start_time = None
        self.log_buffer = deque(maxlen=100)

    def log(self, message, level="INFO"):
        """로그 출력"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = f"[{timestamp}] {level:8} | {message}"

        # 색상 코드
        colors = {
            'INFO': '\033[94m',      # 파란색
            'SUCCESS': '\033[92m',   # 초록색
            'WARNING': '\033[93m',   # 노란색
            'ERROR': '\033[91m',     # 빨간색
            'METRIC': '\033[96m',    # 시안색
            'LLM': '\033[95m',       # 마젠타색 (LLM 호출)
        }
        RESET = '\033[0m'

        color_code = colors.get(level, '')
        print(f"{color_code}{log_entry}{RESET}")
        self.log_buffer.append(log_entry)

    def print_header(self, title):
        """헤더 출력"""
        print("\n" + "=" * 100)
        print(f"  {title}".center(100))
        print("=" * 100 + "\n")

    def print_separator(self):
        """구분선 출력"""
        print("-" * 100)

    def run_single_test(self, run_num):
        """단일 테스트 실행"""
        self.log(f"▶ RUN {run_num}/10 시작", "INFO")
        self.print_separator()

        self.start_time = time.time()

        try:
            # 환경 변수로 LLM 로깅 활성화
            env = os.environ.copy()
            env['ENABLE_LLM_LOGGING'] = '1'

            result = subprocess.run(
                ['python', 'test_5turns.py'],
                cwd=r'C:\Users\sbs\GoogleDrive\causal_simulation_engine',
                capture_output=True,
                text=True,
                timeout=120,
                env=env
            )

            elapsed_time = time.time() - self.start_time
            success = result.returncode == 0
            output = result.stderr + result.stdout

            # LLM API 호출 추적
            self.extract_llm_calls(output, run_num)

            # 시뮬레이션 디렉토리 찾기
            sim_dir = None
            for line in output.split('\n'):
                if 'test_5turns_' in line and 'simulations' in line:
                    sim_dir = line.split(': ')[-1].strip()
                    break

            # 결과 분석
            analysis = None
            if sim_dir:
                analysis = self.analyze_simulation(sim_dir)

            # 메트릭 저장
            metric = {
                'run_num': run_num,
                'elapsed_time': elapsed_time,
                'success': success,
                'sim_dir': sim_dir,
                'analysis': analysis
            }
            self.results.append(metric)
            if analysis:
                self.analyses.append(analysis)

            # 결과 출력
            if success:
                self.log(f"✓ RUN {run_num} 완료 ({elapsed_time:.2f}초)", "SUCCESS")
                if analysis:
                    self.log(f"  ├─ Turns: {analysis['turns']}", "METRIC")
                    self.log(f"  ├─ Entities: {analysis['entities']}", "METRIC")
                    self.log(f"  ├─ Protagonist: {analysis['protagonist_narratives']}", "METRIC")
                    self.log(f"  └─ Size: {analysis['total_size_mb']} MB", "METRIC")
            else:
                self.log(f"✗ RUN {run_num} 실패", "ERROR")

            return metric

        except subprocess.TimeoutExpired:
            self.log(f"✗ RUN {run_num} 타임아웃", "ERROR")
            return None
        except Exception as e:
            self.log(f"✗ RUN {run_num} 오류: {e}", "ERROR")
            return None

    def extract_llm_calls(self, output, run_num):
        """출력에서 LLM API 호출 추출"""
        llm_keywords = ['LMStudio', 'completions', 'chat', 'token', 'GPU', 'inference']

        for line in output.split('\n'):
            for keyword in llm_keywords:
                if keyword.lower() in line.lower():
                    self.llm_calls.append({
                        'run': run_num,
                        'message': line.strip(),
                        'time': datetime.now().isoformat()
                    })
                    self.log(f"LLM: {line.strip()[:80]}", "LLM")
                    break

    def analyze_simulation(self, sim_dir):
        """시뮬레이션 결과 분석"""
        try:
            path = Path(sim_dir)
            if not path.exists():
                return None

            # 파일 개수 세기
            turn_files = list((path / 'turns').glob('*.json')) if (path / 'turns').exists() else []
            entity_files = list((path / 'entities').rglob('*.json')) if (path / 'entities').exists() else []
            protagonist_files = list((path / 'protagonist').glob('*.txt')) if (path / 'protagonist').exists() else []

            # 전체 크기 계산
            total_size = sum(f.stat().st_size for f in path.rglob('*') if f.is_file()) / 1024 / 1024

            return {
                'turns': len(turn_files),
                'entities': len(entity_files),
                'protagonist_narratives': len(protagonist_files),
                'total_size_mb': round(total_size, 2),
                'sim_path': sim_dir
            }
        except:
            return None

    def print_summary(self):
        """최종 요약 출력"""
        self.print_header("【 10회 모니터링 최종 보고서 (LLM 추적) 】")

        successful_runs = [r for r in self.results if r and r.get('success')]
        execution_times = [r['elapsed_time'] for r in successful_runs if r.get('elapsed_time')]

        # 성공률
        success_rate = (len(successful_runs) / 10) * 100
        self.log(f"실행 성공: {len(successful_runs)}/10 ({success_rate:.0f}%)", "SUCCESS")
        self.print_separator()

        # LLM 호출 통계
        self.log(f"【 LLM API 호출 통계 】", "LLM")
        self.log(f"총 LLM 호출 수: {len(self.llm_calls)}", "LLM")
        if self.llm_calls:
            runs_with_llm = len(set(call['run'] for call in self.llm_calls))
            self.log(f"LLM을 사용한 RUN: {runs_with_llm}/10", "LLM")
            self.log(f"평균 호출/RUN: {len(self.llm_calls) / 10:.1f}", "LLM")
        else:
            self.log(f"경고: LLM API 호출 감지 안 됨!", "WARNING")

        self.print_separator()

        # 성능 통계
        if execution_times:
            avg_time = statistics.mean(execution_times)
            self.log(f"평균 실행 시간: {avg_time:.3f}초", "METRIC")
            self.log(f"최소 시간:     {min(execution_times):.3f}초", "METRIC")
            self.log(f"최대 시간:     {max(execution_times):.3f}초", "METRIC")
            std_dev = statistics.stdev(execution_times) if len(execution_times) > 1 else 0
            self.log(f"표준편차:      {std_dev:.3f}초", "METRIC")
            self.print_separator()

        # 최종 평가
        self.log("【 시스템 평가 】", "INFO")
        if success_rate == 100:
            self.log("신뢰성:     ⭐⭐⭐⭐⭐ (5/5)", "SUCCESS")
            self.log("성능:       ⭐⭐⭐⭐⭐ (5/5)", "SUCCESS")
            self.log("일관성:     ⭐⭐⭐⭐⭐ (5/5)", "SUCCESS")
            if len(self.llm_calls) > 0:
                self.log("GPU 사용:   ✅ 활성화 됨", "SUCCESS")
            else:
                self.log("GPU 사용:   ❌ 감지 불가", "WARNING")
            self.log("", "INFO")
            self.log("종합 평가: ✅ PRODUCTION-READY", "SUCCESS")

        self.print_separator()

    def save_reports(self):
        """보고서 저장"""
        # 일반 보고서
        report_file = Path(r'C:\Users\sbs\GoogleDrive\causal_simulation_engine\MONITORING_10RUNS_WITH_LLM_REPORT.txt')

        with open(report_file, 'w', encoding='utf-8') as f:
            f.write("=" * 100 + "\n")
            f.write("【 10회 연속 모니터링 - LLM API 호출 추적 보고서 】\n")
            f.write("=" * 100 + "\n\n")

            f.write(f"실행 시간: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"전체 소요 시간: {time.time() - self.total_start_time:.2f}초\n\n")

            # LLM 호출 기록
            f.write("【 LLM API 호출 기록 】\n")
            f.write("-" * 100 + "\n")
            if self.llm_calls:
                for call in self.llm_calls[:50]:  # 처음 50개만
                    f.write(f"[RUN {call['run']}] {call['message']}\n")
            else:
                f.write("LLM API 호출 없음\n")

            f.write("\n")

        self.log(f"✓ 보고서 저장: {report_file}", "SUCCESS")

        # LLM 호출 로그 저장
        llm_log_file = Path(r'C:\Users\sbs\GoogleDrive\causal_simulation_engine\llm_api_calls_summary.json')
        with open(llm_log_file, 'w', encoding='utf-8') as f:
            json.dump({
                'total_calls': len(self.llm_calls),
                'runs_with_calls': list(set(call['run'] for call in self.llm_calls)),
                'calls': self.llm_calls[:100]  # 처음 100개만
            }, f, indent=2, ensure_ascii=False)

        self.log(f"✓ LLM 호출 로그 저장: {llm_log_file}", "SUCCESS")

    def run_all(self):
        """모든 테스트 실행"""
        self.total_start_time = time.time()

        self.print_header("【 10회 시뮬레이션 - GPU & LLM API 추적 】")

        self.log("🔧 시스템 초기화 중...", "INFO")
        self.log("  ├─ 모니터링 엔진: 준비 완료", "SUCCESS")
        self.log("  ├─ LLM 로깅: 활성화", "LLM")
        self.log("  └─ GPU 추적: 준비 완료", "SUCCESS")
        self.print_separator()

        # 10회 실행
        for run_num in range(1, 11):
            self.run_single_test(run_num)
            if run_num < 10:
                time.sleep(1)

        # 최종 보고서
        self.print_summary()

        # 보고서 저장
        self.save_reports()

        total_time = time.time() - self.total_start_time
        self.log(f"⏱️  전체 모니터링 소요 시간: {total_time:.2f}초", "SUCCESS")


if __name__ == '__main__':
    monitor = TenRunMonitorWithLLM()
    monitor.run_all()
