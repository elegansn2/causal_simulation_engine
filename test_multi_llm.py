#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
멀티 LLM 매니저 테스트
LMStudio + OLLAMA 병렬 처리 테스트
"""

import sys
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

from infrastructure.multi_llm_manager import MultiLLMManager, LLMTask

print("=" * 100)
print("【 멀티 LLM 매니저 테스트 】")
print("=" * 100 + "\n")

# 매니저 초기화
print("Step 1: 멀티 LLM 매니저 초기화...")
manager = MultiLLMManager(use_lmstudio=True, use_ollama=True)
print()

# 통계 출력
print("Step 2: 클라이언트 상태 확인...")
print("-" * 100)
stats = manager.get_stats()
print(f"총 클라이언트: {stats['total_clients']}")
print(f"활성 클라이언트: {stats['active_clients']}")
print()

for client_stat in stats['clients']:
    status = "✅ 연결됨" if client_stat['connected'] else "❌ 미연결 (fallback 모드)"
    print(f"  [{client_stat['name']}] {status}")
    print(f"    모델: {client_stat['model']}")
    print(f"    엔드포인트: {client_stat['endpoint']}")
print()

# 단일 작업 테스트
print("Step 3: 단일 작업 테스트...")
print("-" * 100)

task = LLMTask(
    task_id="test_001",
    prompt="한 문장으로: 인공지능이란",
    max_tokens=50
)

result = manager.process_single_task(task, client_index=0)
print(f"작업 ID: {result['task_id']}")
print(f"사용 클라이언트: {result.get('client', 'Unknown')}")
print(f"상태: {result.get('status')}")
print(f"응답: {result.get('text', '')[:100]}")
print()

# 배치 작업 테스트
print("Step 4: 배치 작업 병렬 처리 테스트...")
print("-" * 100)

tasks = [
    LLMTask(task_id=f"batch_{i:03d}", prompt=f"숫자 {i}에 대해 한 문장으로 설명", max_tokens=30)
    for i in range(5)
]

print(f"{len(tasks)}개 작업을 병렬 처리 중...\n")

results = manager.process_batch(tasks, max_workers=4)

print(f"완료된 작업: {len(results)}개\n")

for result in results[:3]:  # 처음 3개만 출력
    print(f"  [{result['task_id']}] 클라이언트: {result.get('client', 'Unknown')}")
    print(f"    상태: {result.get('status')}")
    print(f"    응답: {result.get('text', '')[:80]}")
    print()

# 최종 통계
print("=" * 100)
print("【 최종 통계 】")
print("=" * 100)
manager.log_stats()

print("\n✅ 테스트 완료!")
