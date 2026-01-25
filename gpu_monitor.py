"""
GPU 실시간 모니터링 (1초 간격)
"""

import subprocess
import time
import sys
from datetime import datetime

def get_gpu_info():
    """nvidia-smi로 GPU 정보 가져오기"""
    try:
        result = subprocess.run(
            ['nvidia-smi', '--query-gpu=index,name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw,power.limit',
             '--format=csv,noheader,nounits'],
            capture_output=True,
            text=True,
            timeout=2
        )

        if result.returncode == 0:
            return result.stdout.strip().split('\n')
        else:
            return None
    except Exception as e:
        return None

def format_bar(value, max_value, width=30):
    """프로그레스 바 생성"""
    filled = int((value / max_value) * width)
    bar = '█' * filled + '░' * (width - filled)
    return bar

def clear_screen():
    """화면 클리어 (Windows)"""
    print('\033[2J\033[H', end='')

def main():
    print("Starting GPU Monitor (Press Ctrl+C to stop)...")
    time.sleep(1)

    try:
        while True:
            clear_screen()

            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print("=" * 100)
            print(f"GPU Monitor - {timestamp}")
            print("=" * 100)
            print()

            gpu_data = get_gpu_info()

            if gpu_data:
                for gpu_line in gpu_data:
                    if not gpu_line.strip():
                        continue

                    # CSV 파싱 (공백 포함 가능)
                    parts = [p.strip() for p in gpu_line.split(',')]

                    if len(parts) >= 8:
                        idx = parts[0].strip()
                        name = parts[1].strip()
                        util = parts[2].strip()
                        mem_used = parts[3].strip()
                        mem_total = parts[4].strip()
                        temp = parts[5].strip()
                        power_draw = parts[6].strip()
                        power_limit = parts[7].strip()

                        try:
                            util_val = float(util) if util else 0
                            mem_used_val = float(mem_used) if mem_used else 0
                            mem_total_val = float(mem_total) if mem_total else 1
                            temp_val = float(temp) if temp else 0
                            power_draw_val = float(power_draw) if power_draw else 0
                            power_limit_val = float(power_limit) if power_limit else 1

                            mem_percent = (mem_used_val / mem_total_val * 100) if mem_total_val > 0 else 0
                            power_percent = (power_draw_val / power_limit_val * 100) if power_limit_val > 0 else 0

                            print(f"GPU {idx}: {name}")
                            print("-" * 100)

                            # GPU 사용률
                            util_bar = format_bar(util_val, 100, 40)
                            print(f"  GPU Utilization : {util_bar} {util_val:5.1f}%")

                            # 메모리 사용
                            mem_bar = format_bar(mem_percent, 100, 40)
                            print(f"  Memory Usage    : {mem_bar} {mem_used_val:5.0f}/{mem_total_val:5.0f} MB ({mem_percent:5.1f}%)")

                            # 온도
                            temp_bar = format_bar(temp_val, 100, 40)
                            print(f"  Temperature     : {temp_bar} {temp_val:5.1f}°C")

                            # 전력
                            power_bar = format_bar(power_percent, 100, 40)
                            print(f"  Power Draw      : {power_bar} {power_draw_val:5.1f}/{power_limit_val:5.1f} W ({power_percent:5.1f}%)")

                            print()

                        except ValueError:
                            print(f"  [Error parsing GPU {idx} data]")
                            print()
            else:
                print("  [NVIDIA-SMI not available or no GPUs detected]")
                print()

            print("=" * 100)
            print("Monitoring... (Press Ctrl+C to stop)")
            print("=" * 100)

            time.sleep(1)

    except KeyboardInterrupt:
        print("\n\nGPU Monitor stopped.")
        sys.exit(0)

if __name__ == '__main__':
    main()
