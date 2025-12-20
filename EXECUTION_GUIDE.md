# 시뮬레이션 엔진 실행 가이드

## 전체 실행 흐름

```
┌─────────────────────────────────────────────────────┐
│  LMStudio 서버 시작                                  │
│  (터미널 1 - 별도 유지)                             │
│  lmstudio start --model gemma-3-9b --port 1234     │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│  시뮬레이션 엔진 실행                                │
│  (터미널 2)                                         │
│  python main.py --init-simple  또는                │
│  python main.py --init                             │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│  시뮬레이션 실행 (8-Phase Turn Loop)                 │
│  - 메모리 최적화                                    │
│  - 세계 시뮬레이션 (Hybrid Agent)                   │
│  - Entity 시뮬레이션 (병렬 LLM)                     │
│  - 충돌 해결 (Reconciliation)                      │
│  - 데이터 저장                                      │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│  결과 확인                                          │
│  ./simulation/simulation_[timestamp]/                │
└─────────────────────────────────────────────────────┘
```

## 단계별 실행

### 1단계: 사전 확인

**필요한 요소**:
- Python 3.8+ (확인: `python --version`)
- LMStudio 설치됨 (https://lmstudio.ai/)
- Gemma-3-9B 모델 다운로드됨 (LMStudio에서 검색 후 다운로드)
- RTX 3090 x2 (또는 동등의 GPU)

**설치된 패키지 확인**:
```bash
pip list | grep -E "requests|numpy|networkx|pyyaml"
```

필요시 설치:
```bash
pip install requests numpy networkx pyyaml
```

### 2단계: LMStudio 서버 시작 (터미널 1)

**GUI 방식 (권장)**:
1. LMStudio 애플리케이션 실행
2. 좌측 메뉴에서 "Local Server" 클릭
3. Gemma-3-9B 모델 선택
4. "Start Server" 버튼 클릭
5. 로그에서 다음 메시지 확인:
   ```
   Server started on http://localhost:1234
   ```

**CLI 방식**:
```bash
lmstudio start --model gemma-3-9b --port 1234
```

**웹 대시보드로 확인**:
- 브라우저에서 http://localhost:1234 방문
- LMStudio 웹 UI가 표시되면 서버 정상

### 3단계: 시뮬레이션 실행 (터미널 2)

**빠른 실행 (기본 설정)**:
```bash
cd C:\Users\sbs\GoogleDrive\causal_simulation_engine
python main.py --init-simple
```

**대화형 실행 (상세 설정)**:
```bash
cd C:\Users\sbs\GoogleDrive\causal_simulation_engine
python main.py --init
```

프롬프트가 나타나면 다음을 입력:

```
시작 연도: 1900
종료 연도: 1920
초기 인구: 100
지리적 배경: 한반도의 산촌 마을
주인공 수: 5
주요 사건: 일제 강점기 시작
```

### 4단계: 시뮬레이션 진행 상황 모니터링

시뮬레이션이 실행되면 다음과 같은 로그가 출력됩니다:

```
2024-12-16 12:34:56 - __main__ - INFO - Creating new simulation...
2024-12-16 12:34:57 - __main__ - INFO - Simulation directory: ./simulation/simulation_20241216_123456/
2024-12-16 12:34:58 - core.initialization - INFO - Initializing world...
2024-12-16 12:34:59 - core.turn_orchestrator - INFO - Executing turn 1 of 80...
2024-12-16 12:35:10 - core.turn_orchestrator - INFO - Phase 2: World Simulation...
2024-12-16 12:35:15 - core.turn_orchestrator - INFO - Phase 3: Entity Simulation (4 entities)...
2024-12-16 12:35:45 - core.turn_orchestrator - INFO - Phase 4: Reconciliation...
```

### 5단계: 결과 확인

시뮬레이션이 완료되면 결과가 저장됩니다:

```
./simulation/simulation_20241216_123456/
├── entities/                    # 개별 Entity 상태
│   ├── entity_001.json
│   ├── entity_002.json
│   └── ...
├── turns/                       # Turn별 결과
│   ├── turn_000000.json
│   ├── turn_000001.json
│   └── ...
├── world_states/                # 세계 상태
│   ├── world_000000.json
│   └── ...
├── config.json                  # 초기 설정
├── simulation.log               # 실행 로그
└── checkpoints/                 # 복구 포인트
    └── checkpoint_001.json
```

**주요 파일 설명**:

- **entity_*.json**: 각 Entity의 완전한 정보 (성격, 상태, 히스토리)
- **turn_*.json**: 각 Turn의 이벤트, 변화, 서술
- **world_*.json**: 세계의 수치 상태 (인구, 부, 긴장도 등)
- **config.json**: 초기 시뮬레이션 설정

## 실행 모드별 설명

### Mode 1: 빠른 시작 (--init-simple)

```bash
python main.py --init-simple
```

**특징**:
- 기본 설정으로 자동 실행
- 사용자 입력 불필요
- 약 2-5분 내에 완료 (20-40 turns)
- 모든 기능 테스트 가능

**출력 예**:
```
============================================================
인과추론 시뮬레이션 엔진 - 기본 실행
============================================================
[INFO] 초기 설정 로드 중...
[INFO] Entities 5명 생성: Alice, Bob, Charlie, Diana, Eve
[INFO] Turn 1 시작...
[INFO] 세계 상태: 인구=100, 부=5000, 긴장도=0.35
...
[SUCCESS] 시뮬레이션 완료!
결과 위치: ./simulation/simulation_20241216_123456/
```

### Mode 2: 대화형 설정 (--init)

```bash
python main.py --init
```

**프롬프트**:

1. **연도 설정**
   ```
   시작 연도 (기본 1900): 1900
   종료 연도 (기본 1920): 1920
   ```

2. **인구 설정**
   ```
   초기 인구 (기본 100): 100
   ```

3. **지리적 배경**
   ```
   지리적 배경 (예: 한반도 산촌 마을): 한반도의 산촌 마을
   ```

4. **Entity 설정**
   ```
   주인공 수 (기본 5): 5
   주요 사건 (예: 일제 강점기): 일제 강점기 시작
   ```

### Mode 3: 기존 시뮬레이션 재개

```bash
# 저장된 시뮬레이션 목록 보기
python main.py --list

# 특정 시뮬레이션 재개
python main.py --resume simulation_20241216_123456
```

## 설정 커스터마이징

### LMStudio 설정 변경

`config/lmstudio_config.yaml`:

```yaml
llm_server:
  base_url: "http://localhost:1234/v1"
  model: "gemma3"
  temperature: 0.9          # 높을수록 창의적 (0.0~2.0)
  top_p: 0.95              # 다양성 (0.0~1.0)
  max_tokens: 2048         # 생성 길이
  timeout: 300             # 초 단위

performance:
  max_concurrent_requests: 2  # 동시 요청 수
  entity_batch_size: 10       # 한 번에 처리할 Entity
```

**권장 설정 (성능별)**:

- **빠른 실행**: temperature=0.5, max_tokens=1024, batch_size=10
- **균형**: temperature=0.9, max_tokens=2048, batch_size=5
- **고품질**: temperature=1.2, max_tokens=3000, batch_size=3

## 트러블슈팅

### 문제 1: "Cannot connect to http://localhost:1234"

```bash
# 1. LMStudio 서버 상태 확인
curl http://localhost:1234/

# 2. 포트 확인 (Windows)
netstat -ano | findstr :1234

# 3. 방화벽 확인
# Windows Defender 방화벽에서 Python 허용 확인

# 해결: LMStudio 서버 재시작
lmstudio stop
lmstudio start --model gemma-3-9b --port 1234
```

### 문제 2: "CUDA out of memory"

```bash
# 1. GPU 메모리 확인
nvidia-smi

# 2. 설정 감소
# config/lmstudio_config.yaml에서:
performance:
  max_concurrent_requests: 1    # 2에서 1로 감소
  entity_batch_size: 5          # 10에서 5로 감소

llm_server:
  max_tokens: 1024              # 2048에서 감소

# 3. 더 작은 모델 사용
lmstudio start --model gemma-3-2b --port 1234
```

### 문제 3: 느린 응답 속도

```bash
# 1. GPU 활용도 확인
nvidia-smi -l 1

# 2. LMStudio 설정에서 GPU Layers 최대화
# (LMStudio GUI → Local Server → 모델 선택 → GPU Layers 슬라이더를 최대로)

# 3. 다른 애플리케이션 종료
# 특히 GPU 사용 소프트웨어 (게임, 비디오 편집 등)
```

## 실행 예시

### 예시 1: 20년 시뮬레이션 (기본)

```bash
python main.py --init-simple
```

**예상 결과**:
- 실행 시간: 3-5분 (RTX 3090 x2)
- Entity: 5-10명 (초기 5명 + 신생아)
- Turns: 80 (20년 × 4 quarters)
- 주요 이벤트: 15-20개

### 예시 2: 100년 시뮬레이션 (상세)

```bash
python main.py --init

# 설정:
# 시작: 1850년
# 종료: 1950년
# 인구: 500
# 배경: 조선 후기 ~ 일제강점기 ~ 광복 후
# Entities: 20명
```

**예상 결과**:
- 실행 시간: 30-45분
- Entity: 20-100명 (대규모 세대 교체)
- Turns: 400 (100년 × 4 quarters)
- 주요 이벤트: 50-100개

### 예시 3: 기존 시뮬레이션 분석

```bash
# 목록 확인
python main.py --list

# 출력 예:
# Available simulations:
# 1. simulation_20241216_120000
# 2. simulation_20241216_121500
# 3. simulation_20241215_190000

# 특정 시뮬레이션 분석
python main.py --resume simulation_20241216_120000
```

## 성능 기대값 (RTX 3090 x2 기준)

| 지표 | 값 |
|------|-----|
| 텍스트 생성 속도 | 30-40 토큰/초 |
| 엔티티당 턴 처리 시간 | 2-3초 |
| 20년 시뮬레이션 | 3-5분 |
| 100년 시뮬레이션 | 30-45분 |
| 메모리 사용 | 18-25GB (LLM) |
| GPU 메모리 | 30-35GB |

## 최적화 팁

1. **병렬 실행**: LMStudio 서버를 유지한 채 여러 시뮬레이션 실행
2. **배치 처리**: entity_batch_size를 10으로 설정 (5-10개씩 처리)
3. **캐싱**: prompt_caching을 활성화하면 반복 프롬프트 15-30% 빨라짐
4. **GPU 메모리**: nvidia-smi로 모니터링하며 max_concurrent_requests 조정

## 다음 단계

1. **시뮬레이션 완료 후**:
   - `simulation/simulation_*/` 디렉토리에서 결과 파일 확인
   - JSON 파일들을 분석하여 인과 관계 추출
   - 타임라인/연대기 자동 생성

2. **결과 분석**:
   - Entity 관계 그래프 시각화
   - 인과 경로 추적
   - 창발 현상 감지

3. **추가 기능** (향후):
   - 웹 대시보드
   - 다중 시뮬레이션 비교
   - 반사실적 분석 (What-if)
   - 시각화 (가계도, 타임라인)

## 도움말

```bash
# 전체 옵션 보기
python main.py --help

# 로그 레벨 설정
# logging.basicConfig에서 level 변경
# DEBUG: 매우 상세
# INFO: 일반 정보
# WARNING: 경고만
# ERROR: 오류만

# 특정 로그만 보기
grep "Phase" simulation.log
grep "Entity" simulation.log
grep "ERROR" simulation.log
```

---

**준비 완료!** LMStudio 서버를 시작하고 `python main.py --init-simple`을 실행하세요.
