# 인과추론 시뮬레이션 엔진 (Hybrid AI + LMStudio)

## 🎯 개요

**Hybrid AI Architecture (LLM + Autonomous Code Execution)**를 기반으로 한 비결정적 인과추론 시뮬레이션 엔진입니다.

**⭐ NEW**: **LMStudio API 통합** - 로컬 GPU(RTX 3090 x2)에서 구동하는 **Gemma3**로 자율적 시뮬레이션 실행!

## 🚀 빠른 시작

### 1단계: LMStudio 시작 (별도 터미널)

```bash
lmstudio start --model gemma-3-9b --port 1234
```

로그 확인: `Server started on http://localhost:1234`

### 2단계: 시뮬레이션 실행

```bash
cd C:/Users/sbs/GoogleDrive/causal_simulation_engine

# 대화형 초기화
python main.py --init

# 또는 기본 설정으로
python main.py --init-simple

# 또는 데모 실행
python demo.py
```

**상세 설정**: [LMSTUDIO_SETUP.md](./LMSTUDIO_SETUP.md) 참고

## ✨ 핵심 특징

- ✨ **Hybrid AI**: LLM(창의적 생성) + Code(계산/관리) 자율 선택
- 🎲 **Non-Deterministic**: 매 실행마다 다른 결과 생성
- 🌊 **Emergent**: 개별 Entity 행동에서 창발하는 예측 불가능한 현상
- 🔗 **Non-Linear**: 복잡한 인과 관계 네트워크
- 🖥️ **로컬 LLM**: LMStudio를 통한 Gemma3 (인터넷 불필요)
- ⚡ **GPU 가속**: RTX 3090 x2로 초고속 처리

## 📁 디렉토리 구조

```
causal_simulation_engine/
├── agents/
│   ├── base_agent.py              # Agent 인터페이스
│   ├── llm_agents.py              # LLM Agent (LMStudio 통합) ⭐
│   ├── code_agents.py             # Code Agent
│   └── hybrid_agents.py           # Hybrid Agent
│
├── infrastructure/
│   ├── llm_client.py              # LMStudio API 클라이언트 ⭐
│   ├── memory_manager.py          # 메모리/캐시
│   ├── disk_io_manager.py         # 파일 I/O
│   ├── probability_engine.py      # 확률 엔진
│   └── graph_manager.py           # 관계/계보 그래프
│
├── core/
│   ├── schemas.py                 # 데이터 스키마
│   ├── initialization.py          # 초기화
│   └── turn_orchestrator.py       # 실행 조율
│
├── config/
│   ├── __init__.py                # 설정 로더 ⭐
│   └── lmstudio_config.yaml       # LMStudio 설정 ⭐
│
├── main.py                        # CLI 엔트리포인트
├── demo.py                        # 기능 데모
├── LMSTUDIO_SETUP.md             # LMStudio 상세 가이드 ⭐
├── IMPLEMENTATION_GUIDE.md        # 구현 가이드
└── simulation/                    # 시뮬레이션 결과
```

## 🤖 LMStudio 통합

### LLM 클라이언트 사용

```python
from infrastructure.llm_client import get_llm_client

# 자동으로 LMStudio에 연결
client = get_llm_client()

# 텍스트 생성
response = client.complete("프롬프트...", max_tokens=512)
print(response['text'])  # 생성된 텍스트

# JSON 생성 (자동 파싱)
response = client.generate_json("...")
data = response['data']  # JSON 딕셔너리

# 통계
client.log_stats()
```

### 연결 테스트

```bash
# Python에서 직접 테스트
python -c "
from infrastructure.llm_client import get_llm_client
client = get_llm_client()
print('연결 상태:', client.get_stats())
"

# 웹 대시보드
# http://localhost:1234
```

### 설정 파일

`config/lmstudio_config.yaml`:
```yaml
llm_server:
  base_url: "http://localhost:1234/v1"
  model: "gemma3"
  temperature: 0.9        # 높은 창의성
  max_tokens: 2048
  timeout: 300

simulation_defaults:
  use_llm: true           # LLM 활성화
```

## 🧠 Agent 시스템

### LLM-Based Agents (LMStudio에서 실행)

모두 **Gemma3**를 통해 자동으로 JSON 출력을 생성합니다:

- **EntityLifeStoryGenerator**: Entity의 인생 스토리 생성
  - 입력: Entity 정보, 시간 범위, 무작위 힌트
  - 출력: 서사, 주요 이벤트, 내적/외적 변화

- **CharacterPsychologySimulator**: 심리 상태 및 의사결정
  - 입력: 성격, 감정, 결정 상황
  - 출력: 의식/무의식 동기, 결정, 내적 갈등

- **NarrativeEventGenerator**: 사건의 상세 서사
- **WorldNarrativeGenerator**: 세계 상태의 서술적 설명

### Code-Based Agents

- **WorldStateCalculator**: 인구, 부, 긴장도 등 수치 계산
- **ProbabilityCalculator**: 확률 분포 계산
- **EventConsistencyValidator**: 이벤트 논리적 검증
- **EmergentEventDetector**: 창발적 패턴 감지

### Hybrid Agents

- **WorldStateAgent**: 수치 계산(Code) + 서술 생성(LLM)
- **EventReconciliationAgent**: 충돌 감지(Code) + 해결(LLM)
- **GenealogyTracker**: 계보 관리(Code) + 스토리(LLM)

## 🔄 Turn 실행 흐름 (8 Phase)

```
┌─────────────────────────────────────────┐
│       TURN EXECUTION (8 Phases)         │
├─────────────────────────────────────────┤
│                                         │
│ 1. PREPARATION                          │
│    ├─ 메모리 최적화                    │
│    ├─ 난수 컨텍스트 생성              │
│    └─ 필요한 데이터 로드              │
│                                         │
│ 2. WORLD SIMULATION (Hybrid Agent)      │
│    ├─ 수치 계산: Code                 │
│    └─ 서술 생성: LLM                  │
│                                         │
│ 3. ENTITY SIMULATION (병렬 LLM)        │
│    ├─ Entity별 Life Story 생성        │
│    └─ 심리 상태 시뮬레이션            │
│                                         │
│ 4. RECONCILIATION (Hybrid)              │
│    ├─ 충돌 감지: Code                 │
│    └─ 충돌 해결: LLM                  │
│                                         │
│ 5. DRAMATIC SELECTION                   │
│    └─ 중요 이벤트 선택                │
│                                         │
│ 6. STATE UPDATE                         │
│    ├─ Entity 상태 업데이트           │
│    └─ 그래프 업데이트                 │
│                                         │
│ 7. PERSISTENCE                          │
│    ├─ 데이터 저장                     │
│    └─ 체크포인트 생성                 │
│                                         │
│ 8. NEXT TURN PREPARATION                │
│    └─ 다음 Turn 준비                  │
│                                         │
└─────────────────────────────────────────┘
```

## ⚡ 성능 (RTX 3090 x2)

| 작업 | 모델 | 속도 | 메모리 | 토큰/초 |
|------|------|------|--------|---------|
| Entity Story | Gemma 3-9B | 빠름 | 18GB | 30-40 |
| Psychology | Gemma 3-9B | 빠름 | 18GB | 30-40 |
| Demo | Phi-2 | 매우빠름 | 6GB | 80-100 |

## 🔧 설정

### LMStudio 모델 선택

```yaml
# config/lmstudio_config.yaml
llm_server:
  model: "gemma-3-9b"      # 권장
  # model: "gemma-3-27b"   # 더 정확함 (더 느림)
  # model: "phi-2"         # 매우 빠름 (덜 정확함)
```

### 병렬 처리

```yaml
performance:
  max_concurrent_requests: 2  # RTX 3090 x2 최적
  entity_batch_size: 10      # 한 번에 처리할 Entity
```

## 🆘 트러블슈팅

### LMStudio 연결 오류

```bash
# 1. 서버 확인
lmstudio start --model gemma-3-9b --port 1234

# 2. 포트 확인
netstat -an | grep 1234  # Unix
netstat -an | findstr 1234  # Windows

# 3. 대시보드 확인
http://localhost:1234
```

### 메모리 부족

```bash
# 더 작은 모델 사용
lmstudio start --model phi-2 --port 1234

# 또는 원본 모델로 Batch 크기 감소
# config/lmstudio_config.yaml
performance:
  entity_batch_size: 5
```

### 느린 응답

- `max_tokens` 감소
- `temperature` 낮추기
- 더 빠른 모델 사용 (Phi-2)

더 자세한 정보: [LMSTUDIO_SETUP.md](./LMSTUDIO_SETUP.md)

## 📊 데이터 구조

### Entity (개인)
```
- 기본 정보: 이름, 생년월일, 성별, 민족
- 성격: 특성, 가치관, 두려움, 욕망
- 상태: 위치, 건강, 부, 직업, 감정
- 관계: 가족, 친구, 직업, 적대
- 히스토리: Turn별 상태, 인생 사건
```

### Event (사건)
```
- 타입: 개인, 사회, 경제, 정치, 자연, 창발
- 내용: 설명, 서사, 참여자
- 영향: 확률, 임팩트, 인과관계
```

### WorldState (세계)
```
- 수치: 인구, 부, 지니계수, 인플레이션
- 사회: 긴장도, 정치 안정성
- 서사: 분위기, 요약, 향후 변화
```

## 🎮 사용 예시

### 새 시뮬레이션 생성

```bash
python main.py --init
# 대화형으로 설정 입력
# - 시작/종료 연도
# - 초기 인구
# - 지리적 배경
# - 주인공 설정
```

### 기존 시뮬레이션 재개

```bash
python main.py --list              # 시뮬레이션 목록 조회
python main.py --resume sim_001    # 특정 시뮬레이션 재개
```

### 데모 실행

```bash
python demo.py  # 모든 기능 테스트
```

## 📝 구현 상태

✅ **완료**
- Core Engine (schemas, orchestrator)
- 10개 Agent (모두 LMStudio 통합)
- Infrastructure (memory, I/O, graphs)
- **LMStudio API Client** ⭐
- **YAML 설정 로더** ⭐
- Demo & Testing

🔄 **진행 중**
- 연대기 자동 생성
- 계보 스토리 생성
- 시각화 (그래프, 가계도)

📋 **계획 중**
- 웹 대시보드
- 다중 시뮬레이션 비교
- 반사실적 분석

## 📚 문서

- [LMSTUDIO_SETUP.md](./LMSTUDIO_SETUP.md) - LMStudio 상세 설정 가이드
- [IMPLEMENTATION_GUIDE.md](./IMPLEMENTATION_GUIDE.md) - 기술 구현 가이드
- [PRD v2](./prd_v2.md) - 전체 사양서 (원본)

## 🎓 학습 자료

1. **기본 개념**
   - Hybrid AI: LLM + Code 협력
   - Non-Determinism: 난수 기반 비결정성
   - Emergence: 개별 → 집단 현상

2. **아키텍처**
   - Agent 패턴
   - Turn-based 실행
   - Graph-based 관계 관리

3. **LMStudio**
   - 로컬 LLM 호스팅
   - API 통합
   - GPU 최적화

## 🚀 시작하기

```bash
# 터미널 1: LMStudio 시작
lmstudio start --model gemma-3-9b --port 1234

# 터미널 2: 시뮬레이션 실행
cd C:/Users/sbs/GoogleDrive/causal_simulation_engine
python main.py --init-simple

# 모니터링
# http://localhost:1234 (LMStudio 대시보드)
# ./simulation/ (결과 파일)
```

**준비 완료! 자율적이고 창발적인 세계를 생성하세요.** 🌍✨

---

**주의**: 처음 실행 시 LMStudio 모델 로딩에 시간이 걸릴 수 있습니다.
로그에서 "Model loaded successfully" 메시지를 기다리세요.

**라이센스**: MIT
