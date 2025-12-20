# 인과추론 시뮬레이션 엔진 - 구현 가이드

## 개요

이 문서는 **Hybrid AI Architecture (LLM + Autonomous Code Execution)**를 기반으로 한 인과추론 시뮬레이션 엔진의 구현 상태와 사용 방법을 설명합니다.

## 구현 완료 항목

### ✓ 1단계: 기반 인프라 (Code Agents)

#### 1.1 Memory Manager (`infrastructure/memory_manager.py`)
- **기능**:
  - LRU 캐시 관리
  - 데이터 압축/해제 (zlib)
  - Context window 최적화
  - 메모리 사용량 모니터링

- **사용 예**:
```python
from infrastructure.memory_manager import MemoryManager

mm = MemoryManager(max_memory_mb=512)
mm.cache_data('entity_001', entity_data)
data = mm.get_cached_data('entity_001')
stats = mm.get_stats()
```

#### 1.2 Disk I/O Manager (`infrastructure/disk_io_manager.py`)
- **기능**:
  - 비동기 파일 I/O
  - 중요도별 Entity 저장
  - Turn 스냅샷 관리
  - 체크포인트 생성/복원

- **사용 예**:
```python
from infrastructure.disk_io_manager import DiskIOManager

dm = DiskIOManager(sim_dir)
dm.save_turn(turn_data)
dm.create_checkpoint(snapshot_data)
```

#### 1.3 Probability Engine (`infrastructure/probability_engine.py`)
- **기능**:
  - 가중치 기반 선택
  - 확률 분포 샘플링 (정규분포, 지수분포)
  - 몬테카를로 시뮬레이션
  - 랜덤 컨텍스트 생성
  - 출생/사망 확률 계산

- **사용 예**:
```python
from infrastructure.probability_engine import ProbabilityEngine

pe = ProbabilityEngine(seed=42)
selected = pe.weighted_choice(['A', 'B', 'C'], [0.2, 0.5, 0.3])
context = pe.generate_random_context(turn=1)
birth_rate, death_rate = pe.calculate_birth_death_probabilities(...)
```

#### 1.4 Graph Manager (`infrastructure/graph_manager.py`)
- **기능**:
  - Entity 관계 그래프 (NetworkX 기반)
  - 인과 관계 그래프
  - 계보 관리 (가계도)
  - 경로 탐색, 커뮤니티 탐지

- **사용 예**:
```python
from infrastructure.graph_manager import EntityGraphManager, GenealogyManager

# Entity 관계
gm = EntityGraphManager()
gm.add_entity('e001', {...})
gm.add_relationship('e001', 'e002', 'friend', weight=0.8)
influence = gm.calculate_influence_score('e001')

# 계보
genealogy = GenealogyManager()
genealogy.add_person('p001', birth_year=1900)
genealogy.add_parent_child('p001', 'p002')
ancestors = genealogy.get_ancestors('p002')
```

### ✓ 2단계: 데이터 스키마 (`core/schemas.py`)

완전히 정의된 데이터클래스:
- `Entity`: 기본 Entity 데이터 구조
- `EntityState`: 특정 Turn의 Entity 상태
- `WorldState`: 세계 상태
- `Event`: 발생한 이벤트
- `CausalNode/CausalEdge`: 인과 관계
- `SimulationConfig`: 시뮬레이션 설정
- `TurnSnapshot`: Turn의 전체 스냅샷

### ✓ 3단계: Agent 시스템

#### 3.1 Base Agent (`agents/base_agent.py`)
- Agent 인터페이스 정의
- 실행 방식 결정 (LLM/Code/Hybrid)
- 실행 로그 기록

#### 3.2 LLM-Based Agents (`agents/llm_agents.py`)
- **EntityLifeStoryGenerator**: Entity의 삶 시뮬레이션
- **CharacterPsychologySimulator**: 심리 상태 및 의사결정
- **NarrativeEventGenerator**: 사건의 서사 생성
- **WorldNarrativeGenerator**: 세계 상태 서술

#### 3.3 Code-Based Agents (`agents/code_agents.py`)
- **WorldStateCalculator**: 세계 상태 수치 계산
- **ProbabilityCalculator**: 확률 계산
- **EventConsistencyValidator**: 이벤트 일관성 검증
- **EmergentEventDetector**: 창발적 이벤트 감지

#### 3.4 Hybrid Agents (`agents/hybrid_agents.py`)
- **WorldStateAgent**: 수치 계산 + 서술 생성
- **EventReconciliationAgent**: 충돌 감지 + 해결
- **GenealogyTracker**: 계보 관리 + 서사 생성

### ✓ 4단계: 초기화 및 실행

#### 4.1 Turn Orchestrator (`core/turn_orchestrator.py`)
- 8단계 Turn 실행 흐름:
  1. PREPARATION: 메모리/난수 준비
  2. WORLD SIMULATION: 세계 상태 계산
  3. ENTITY SIMULATION: Entity 병렬 처리
  4. RECONCILIATION: 이벤트 충돌 해결
  5. DRAMATIC SELECTION: 중요 이벤트 선택
  6. STATE UPDATE: 상태 업데이트
  7. PERSISTENCE: 데이터 저장
  8. NEXT TURN PREPARATION: 다음 Turn 준비

#### 4.2 Initialization (`core/initialization.py`)
- 사용자 입력 기반 초기화
- 초기 Entity 생성
- 세계 상태 설정
- 체크포인트 로드

#### 4.3 Main Entry Point (`main.py`)
```bash
# 새 시뮬레이션 (대화형)
python main.py --init

# 새 시뮬레이션 (기본 설정)
python main.py --init-simple

# 시뮬레이션 재개
python main.py --resume checkpoint_id

# 시뮬레이션 목록
python main.py --list
```

## 비결정성(Non-Determinism) 메커니즘

### 1. 난수 컨텍스트
```python
context = probability_engine.generate_random_context(turn=1)
# context.hints = {'words': [...], 'emotions': [...]}
# context.abstract_prompt = "..."
```

### 2. LLM 온도 설정
- `temperature=0.9` (높은 창의성)
- `top_p=0.95` (다양성)

### 3. 확률 기반 선택
```python
outcome = probability_engine.weighted_choice(
    outcomes,
    probabilities
)
```

## 실행 흐름 예시

```python
from pathlib import Path
from core.initialization import SimulationInitializer
from core.turn_orchestrator import TurnOrchestrator
from infrastructure.disk_io_manager import DiskIOManager

# 1. 초기화
sim_dir = Path("./simulations/sim_001")
initializer = SimulationInitializer(sim_dir)

user_config = {
    'start_year': 1900,
    'end_year': 2000,
    'initial_population': 100,
    'target_population': 1000,
    'protagonist_name': '김철수',
    'protagonist_birth_year': 1981
}

init_data = initializer.initialize_from_user_input(user_config)

# 2. Turn 오케스트레이터 설정
disk_io = DiskIOManager(sim_dir)
orchestrator = TurnOrchestrator(init_data['config'], disk_io)
orchestrator.initialize_simulation(
    init_data['entities'],
    init_data['world_state']
)

# 3. 시뮬레이션 실행
snapshots = orchestrator.run_simulation(max_turns=100)

# 4. 통계 조회
stats = orchestrator.get_statistics()
```

## 프로젝트 구조

```
causal_simulation_engine/
├── core/
│   ├── __init__.py
│   ├── schemas.py           # 데이터 스키마
│   ├── initialization.py    # 초기화 시스템
│   └── turn_orchestrator.py # Turn 실행 조율
│
├── infrastructure/
│   ├── __init__.py
│   ├── memory_manager.py    # 메모리 관리
│   ├── disk_io_manager.py   # 파일 I/O
│   ├── probability_engine.py # 확률 엔진
│   └── graph_manager.py     # 그래프 관리
│
├── agents/
│   ├── __init__.py
│   ├── base_agent.py        # Agent 기본 인터페이스
│   ├── llm_agents.py        # LLM 기반 Agent
│   ├── code_agents.py       # Code 기반 Agent
│   └── hybrid_agents.py     # Hybrid Agent
│
├── main.py                  # 메인 엔트리포인트
├── demo.py                  # 기능 데모
├── README.md
├── IMPLEMENTATION_GUIDE.md
└── simulation/              # 시뮬레이션 실행 결과
```

## 기능 테스트

```bash
python demo.py
```

데모는 다음을 테스트합니다:
- Memory Manager 캐싱
- Graph Manager 관계 관리
- Probability Engine 난수 생성
- Entity 생성 및 상태 관리
- Genealogy 계보 추적
- LLM Agent 스토리 생성
- Disk I/O 파일 저장/로드

## 다음 단계

### 즉시 구현 가능

1. **Claude API 통합**
   - `agents/llm_agents.py`의 `_simulate_llm_call()` 메서드를
   실제 Claude API 호출로 변경

2. **더 정교한 초기화**
   - `core/initialization.py`에서 사용자 입력을 더 상세하게 받기
   - 지역/문화/특수 규칙 설정 확대

3. **연대기 생성**
   - Turn별 이벤트를 마크다운 형식의 연대기로 변환
   - HTML/PDF 출력 옵션 추가

4. **계보 스토리 생성**
   - 가계도 데이터를 서사 형식으로 변환
   - 세대별 이야기 자동 생성

### 장기 개선 사항

1. **시각화**
   - 관계 그래프 시각화 (네트워크 다이어그램)
   - 가계도 시각화
   - 시간대별 인구 통계 그래프

2. **성능 최적화**
   - GPU 기반 확률 계산
   - 병렬 Entity 처리 확대
   - 메모리 압축 알고리즘 개선

3. **고급 기능**
   - 다중 시뮬레이션 비교 분석
   - 반사실적 분석 (Counterfactual)
   - 민감도 분석 (Sensitivity Analysis)

4. **도메인 확장**
   - 다른 영역 (금융, 생태계, 도시)으로 적용
   - 플러그인 아키텍처로 확장 용이

## 주요 설계 특징

### 1. 비선형 인과관계
- 고정된 인과관계가 아닌 동적 생성
- 창발적 이벤트 감지
- 피드백 루프 지원

### 2. 비결정성
- 난수 기반 확률적 분기
- LLM의 높은 온도 설정
- 매 실행마다 다른 스토리

### 3. Hybrid 실행
- LLM: 창의적 생성 (이야기, 심리, 동기)
- Code: 정확한 계산 (확률, 통계, 그래프)
- Hybrid: 수치 + 해석

### 4. 확장성
- 플러그인 방식 Agent 추가 가능
- 새로운 도메인으로 쉽게 이동
- 모듈화된 구조

## 참고 사항

- 현재는 프로토타입 수준
- Claude API 통합 필요
- 더 복잡한 시뮬레이션을 위해서는 메모리/성능 최적화 필요
- 그래프 크기가 커지면 NetworkX 기반 구현의 성능 고려 필요

## 라이센스

MIT License

## 연락처

질문 사항이 있으면 GitHub Issues를 통해 문의하세요.
