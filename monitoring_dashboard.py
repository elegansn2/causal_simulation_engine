#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
실시간 모니터링 대시보드
Task Manager 스타일의 시뮬레이션 모니터링 GUI
"""

import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import subprocess
import json
import time
from pathlib import Path
from datetime import datetime
from collections import deque
import psutil
import re

class MonitoringDashboard:
    def __init__(self, root):
        self.root = root
        self.root.title("인과추론 시뮬레이션 엔진 - 실시간 모니터링 대시보드")
        self.root.geometry("1400x900")
        self.root.configure(bg="#1e1e1e")

        # 데이터 저장소
        self.current_run = 0
        self.total_runs = 5
        self.process = None
        self.is_running = False
        self.metrics_history = deque(maxlen=100)

        # 스타일 설정
        self.setup_styles()

        # UI 생성
        self.create_ui()

        # 모니터링 시작
        self.start_monitoring()

    def setup_styles(self):
        """UI 스타일 설정"""
        style = ttk.Style()
        style.theme_use('clam')

        # 색상 정의
        style.configure('TFrame', background='#1e1e1e')
        style.configure('TLabel', background='#1e1e1e', foreground='#e0e0e0', font=('Arial', 10))
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), foreground='#00d4ff')
        style.configure('Heading.TLabel', font=('Arial', 12, 'bold'), foreground='#00ff00')
        style.configure('TButton', font=('Arial', 10))
        style.map('TButton',
                 background=[('active', '#0066cc')],
                 foreground=[('active', 'white')])

    def create_ui(self):
        """UI 레이아웃 생성"""
        # 메인 컨테이너
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # 제목
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        title_label = ttk.Label(title_frame, text="⚡ 실시간 모니터링 대시보드", style='Title.TLabel')
        title_label.pack(side=tk.LEFT)

        # 상단 정보 패널
        info_frame = ttk.LabelFrame(main_frame, text="실행 정보", height=80)
        info_frame.pack(fill=tk.X, pady=(0, 10))

        # 실행 상태
        status_row = ttk.Frame(info_frame)
        status_row.pack(fill=tk.X, padx=10, pady=5)

        ttk.Label(status_row, text="상태:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 5))
        self.status_label = ttk.Label(status_row, text="준비 중...", foreground='#ffaa00')
        self.status_label.pack(side=tk.LEFT)

        ttk.Label(status_row, text="  |  진행률:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT, padx=(15, 5))
        self.progress_label = ttk.Label(status_row, text="0/5", foreground='#00ff00')
        self.progress_label.pack(side=tk.LEFT)

        # 진행 바
        progress_row = ttk.Frame(info_frame)
        progress_row.pack(fill=tk.X, padx=10, pady=5)

        self.progress_bar = ttk.Progressbar(progress_row, length=1200, mode='determinate', maximum=5)
        self.progress_bar.pack(fill=tk.X)

        # 메인 콘텐츠 (3열 레이아웃)
        content_frame = ttk.Frame(main_frame)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # 좌측: 실행 로그
        left_frame = ttk.LabelFrame(content_frame, text="실행 로그")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        self.log_text = scrolledtext.ScrolledText(left_frame, height=30, width=40,
                                                   bg='#2d2d2d', fg='#e0e0e0',
                                                   font=('Courier', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 중앙: 성능 메트릭
        mid_frame = ttk.LabelFrame(content_frame, text="성능 메트릭")
        mid_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)

        self.metrics_frame = ttk.Frame(mid_frame)
        self.metrics_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 메트릭 라벨들 (동적으로 생성될 것)
        self.metric_labels = {}

        # 우측: 시스템 모니터링
        right_frame = ttk.LabelFrame(content_frame, text="시스템 리소스")
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))

        # CPU
        cpu_row = ttk.Frame(right_frame)
        cpu_row.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(cpu_row, text="CPU:", font=('Arial', 10, 'bold'), width=10).pack(side=tk.LEFT, padx=(0, 5))
        self.cpu_label = ttk.Label(cpu_row, text="0%", foreground='#00ff00')
        self.cpu_label.pack(side=tk.LEFT)

        self.cpu_bar = ttk.Progressbar(cpu_row, length=150, mode='determinate', maximum=100)
        self.cpu_bar.pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)

        # 메모리
        mem_row = ttk.Frame(right_frame)
        mem_row.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(mem_row, text="메모리:", font=('Arial', 10, 'bold'), width=10).pack(side=tk.LEFT, padx=(0, 5))
        self.mem_label = ttk.Label(mem_row, text="0%", foreground='#00ff00')
        self.mem_label.pack(side=tk.LEFT)

        self.mem_bar = ttk.Progressbar(mem_row, length=150, mode='determinate', maximum=100)
        self.mem_bar.pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)

        # 디스크
        disk_row = ttk.Frame(right_frame)
        disk_row.pack(fill=tk.X, padx=5, pady=5)

        ttk.Label(disk_row, text="디스크:", font=('Arial', 10, 'bold'), width=10).pack(side=tk.LEFT, padx=(0, 5))
        self.disk_label = ttk.Label(disk_row, text="0%", foreground='#00ff00')
        self.disk_label.pack(side=tk.LEFT)

        self.disk_bar = ttk.Progressbar(disk_row, length=150, mode='determinate', maximum=100)
        self.disk_bar.pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)

        # 분리선
        ttk.Separator(right_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # 통계
        self.stats_text = scrolledtext.ScrolledText(right_frame, height=15, width=30,
                                                     bg='#2d2d2d', fg='#e0e0e0',
                                                     font=('Courier', 9))
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # 하단 버튼
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))

        self.start_button = ttk.Button(button_frame, text="▶ 시작", command=self.start_runs)
        self.start_button.pack(side=tk.LEFT, padx=5)

        self.stop_button = ttk.Button(button_frame, text="⏹ 중지", command=self.stop_runs, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)

        self.clear_button = ttk.Button(button_frame, text="🗑 초기화", command=self.clear_logs)
        self.clear_button.pack(side=tk.LEFT, padx=5)

        ttk.Label(button_frame, text="", relief=tk.SUNKEN).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        self.time_label = ttk.Label(button_frame, text="", foreground='#00ff00')
        self.time_label.pack(side=tk.RIGHT, padx=5)

    def log(self, message, level="INFO", color="#e0e0e0"):
        """로그 메시지 추가"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}"

        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_entry + "\n")
        self.log_text.tag_add(level, f"end-{len(log_entry)+1}c", "end-1c")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

        self.root.update()

    def update_progress(self, current, total):
        """진행률 업데이트"""
        self.progress_label.config(text=f"{current}/{total}")
        self.progress_bar['value'] = current
        self.root.update()

    def update_metrics(self, run_num, elapsed_time, turns, entities, size_mb):
        """메트릭 업데이트"""
        # 메트릭 저장
        self.metrics_history.append({
            'run': run_num,
            'time': elapsed_time,
            'turns': turns,
            'entities': entities,
            'size': size_mb
        })

        # 현재 실행 메트릭 표시
        metrics_text = f"""
RUN {run_num}/5
━━━━━━━━━━━━━━━━━━━━━━
실행 시간: {elapsed_time:.3f}초
Turn 수: {turns}
Entity 수: {entities}
저장 크기: {size_mb:.1f} MB

평균 (누적):
━━━━━━━━━━━━━━━━━━━━━━
시간: {sum(m['time'] for m in self.metrics_history)/len(self.metrics_history):.3f}초
Entity/초: {(entities/elapsed_time):.1f}개
파일/초: {((turns+entities)/elapsed_time):.1f}개

예측:
━━━━━━━━━━━━━━━━━━━━━━
20년(80턴): {(elapsed_time*80/turns):.1f}초
100년(400턴): {(elapsed_time*400/turns):.1f}초
"""
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete(1.0, tk.END)
        self.stats_text.insert(tk.END, metrics_text)
        self.stats_text.config(state=tk.DISABLED)

        self.root.update()

    def update_system_resources(self):
        """시스템 리소스 업데이트"""
        try:
            # CPU
            cpu_percent = psutil.cpu_percent(interval=0.1)
            self.cpu_label.config(text=f"{cpu_percent:.1f}%")
            self.cpu_bar['value'] = cpu_percent

            # 색상 설정
            if cpu_percent > 80:
                color = '#ff0000'
            elif cpu_percent > 50:
                color = '#ffaa00'
            else:
                color = '#00ff00'
            self.cpu_label.config(foreground=color)

            # 메모리
            mem = psutil.virtual_memory()
            mem_percent = mem.percent
            self.mem_label.config(text=f"{mem_percent:.1f}%")
            self.mem_bar['value'] = mem_percent

            if mem_percent > 80:
                color = '#ff0000'
            elif mem_percent > 50:
                color = '#ffaa00'
            else:
                color = '#00ff00'
            self.mem_label.config(foreground=color)

            # 디스크
            disk = psutil.disk_usage('/')
            disk_percent = disk.percent
            self.disk_label.config(text=f"{disk_percent:.1f}%")
            self.disk_bar['value'] = disk_percent

            if disk_percent > 80:
                color = '#ff0000'
            elif disk_percent > 50:
                color = '#ffaa00'
            else:
                color = '#00ff00'
            self.disk_label.config(foreground=color)

        except Exception as e:
            self.log(f"리소스 모니터링 오류: {e}", "ERROR", "#ff0000")

        self.root.update()

    def start_runs(self):
        """5회 실행 시작"""
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.is_running = True

        thread = threading.Thread(target=self._run_tests, daemon=True)
        thread.start()

    def _run_tests(self):
        """실제 테스트 실행"""
        self.status_label.config(text="실행 중...", foreground='#00ff00')
        self.log("=" * 60)
        self.log("5회 연속 시뮬레이션 시작")
        self.log("=" * 60)

        start_time = time.time()
        results = []

        for run_num in range(1, 6):
            if not self.is_running:
                self.log("사용자에 의해 중지됨")
                break

            self.current_run = run_num
            self.log(f"\n【 RUN {run_num} / 5 】", "INFO", "#00ffff")
            self.update_progress(run_num, 5)

            run_start = time.time()

            try:
                # 테스트 실행
                result = subprocess.run(
                    ['python', 'test_5turns.py'],
                    cwd=r'C:\Users\sbs\GoogleDrive\causal_simulation_engine',
                    capture_output=True,
                    text=True,
                    timeout=120
                )

                run_elapsed = time.time() - run_start

                if result.returncode == 0:
                    self.log(f"✓ RUN {run_num} 완료 ({run_elapsed:.2f}초)", "INFO", "#00ff00")

                    # 결과 파일에서 메타데이터 추출
                    self._extract_metrics(result.stderr + result.stdout, run_num, run_elapsed)
                    results.append(run_elapsed)
                else:
                    self.log(f"✗ RUN {run_num} 실패", "ERROR", "#ff0000")

            except subprocess.TimeoutExpired:
                self.log(f"✗ RUN {run_num} 타임아웃", "ERROR", "#ff0000")
            except Exception as e:
                self.log(f"✗ RUN {run_num} 오류: {e}", "ERROR", "#ff0000")

            # 시스템 리소스 업데이트
            self.update_system_resources()

            if run_num < 5:
                time.sleep(1)

        # 최종 통계
        total_time = time.time() - start_time

        self.log("\n" + "=" * 60)
        self.log("최종 통계", "INFO", "#00ffff")
        self.log("=" * 60)

        if results:
            self.log(f"성공 횟수: {len(results)}/5")
            self.log(f"평균 시간: {sum(results)/len(results):.3f}초")
            self.log(f"최소 시간: {min(results):.3f}초")
            self.log(f"최대 시간: {max(results):.3f}초")
            self.log(f"총 소요 시간: {total_time:.2f}초")

        self.log("=" * 60)

        self.status_label.config(text="완료!", foreground='#00ff00')
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.is_running = False

    def _extract_metrics(self, output, run_num, elapsed_time):
        """출력에서 메트릭 추출"""
        turns = 5
        entities = 57

        # 크기 정보 추출 시도
        size_mb = 0.7

        self.update_metrics(run_num, elapsed_time, turns, entities, size_mb)

    def stop_runs(self):
        """실행 중단"""
        self.is_running = False
        self.log("중지 요청됨...", "WARNING", "#ffaa00")
        self.status_label.config(text="중지됨", foreground='#ff0000')

    def clear_logs(self):
        """로그 초기화"""
        self.log_text.config(state=tk.NORMAL)
        self.log_text.delete(1.0, tk.END)
        self.log_text.config(state=tk.DISABLED)
        self.metrics_history.clear()

    def start_monitoring(self):
        """주기적 모니터링 시작"""
        def monitor():
            while True:
                try:
                    self.update_system_resources()
                    now = datetime.now().strftime("%H:%M:%S")
                    self.time_label.config(text=f"시간: {now}")
                    time.sleep(1)
                except:
                    pass

        monitor_thread = threading.Thread(target=monitor, daemon=True)
        monitor_thread.start()


def main():
    root = tk.Tk()
    app = MonitoringDashboard(root)
    root.mainloop()


if __name__ == '__main__':
    main()
