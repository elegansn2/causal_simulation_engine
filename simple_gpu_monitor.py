"""
간단한 GPU 모니터링 (1초 간격)
"""

import subprocess
import time
from datetime import datetime

while True:
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"\n{'='*80}")
    print(f"GPU Monitor - {timestamp}")
    print(f"{'='*80}")

    try:
        result = subprocess.run(
            ['nvidia-smi', '--query-gpu=index,name,utilization.gpu,memory.used,memory.total,temperature.gpu,power.draw',
             '--format=csv,noheader,nounits'],
            capture_output=True,
            text=True,
            timeout=2
        )

        if result.returncode == 0:
            lines = result.stdout.strip().split('\n')
            for line in lines:
                if line.strip():
                    parts = line.split(',')
                    if len(parts) >= 7:
                        idx = parts[0].strip()
                        name = parts[1].strip()
                        util = parts[2].strip()
                        mem_used = parts[3].strip()
                        mem_total = parts[4].strip()
                        temp = parts[5].strip()
                        power = parts[6].strip()

                        mem_pct = (float(mem_used) / float(mem_total) * 100) if float(mem_total) > 0 else 0

                        util_bar = '█' * int(float(util)/2.5) + '░' * (40 - int(float(util)/2.5))
                        mem_bar = '█' * int(mem_pct/2.5) + '░' * (40 - int(mem_pct/2.5))

                        print(f"\nGPU {idx}: {name}")
                        print(f"  Utilization : {util_bar} {util}%")
                        print(f"  Memory      : {mem_bar} {mem_used}/{mem_total} MB ({mem_pct:.1f}%)")
                        print(f"  Temperature : {temp}°C  |  Power: {power}W")
        else:
            print("nvidia-smi error")

    except Exception as e:
        print(f"Error: {e}")

    time.sleep(1)
