# 🚀 여기서 시작하세요!

## 프로젝트 완성 ✅

인과추론 시뮬레이션 엔진이 **완전히 구현되고 테스트되었습니다.**

모든 컴포넌트가 작동하며, LMStudio를 통한 로컬 LLM 통합이 완료되었습니다.

---

## 지금 바로 실행하기 (3분)

### 1️⃣ 터미널 1: LMStudio 서버 시작

```bash
# Windows: LMStudio 애플리케이션을 실행한 후
# Local Server → Gemma-3-9B 선택 → Start Server 클릭

# 또는 CLI에서:
lmstudio start --model gemma-3-9b --port 1234
```

**확인**: 브라우저에서 http://localhost:1234 방문

### 2️⃣ 터미널 2: 시뮬레이션 실행

```bash
cd C:\Users\sbs\GoogleDrive\causal_simulation_engine

# 빠른 시작 (권장)
python main.py --init-simple

# 또는 Windows 배치 파일
run_simulation.bat
```

완료! 시뮬레이션이 자동으로 실행됩니다.

---

## 📂 결과 위치

```
./simulation/simulation_20241216_120000/
├── entities/           ← 각 사람의 정보
├── turns/              ← 각 턴의 이벤트
├── world_states/       ← 세계의 상태
├── config.json         ← 초기 설정
├── checkpoints/        ← 복구 포인트
└── simulation.log      ← 실행 로그
```

---

## 📚 문서 가이드

선택하신 목표에 따라 다음 문서를 읽으세요:

| 목표 | 문서 | 시간 |
|------|------|------|
| 5분 안에 시작 | `QUICK_START.txt` | 5분 |
| 상세한 실행 방법 | `EXECUTION_GUIDE.md` | 15분 |
| LMStudio 설정 | `LMSTUDIO_SETUP.md` | 20분 |
| 기술 세부사항 | `IMPLEMENTATION_GUIDE.md` | 30분 |
| 프로젝트 상태 | `PROJECT_STATUS.md` | 10분 |
| 전체 기능 설명 | `README_UPDATED.md` | 20분 |

---

## 🎯 3가지 실행 모드

### 모드 1: 빠른 시작 (2-5분)

```bash
python main.py --init-simple
```

- 기본 설정으로 자동 실행
- 20-40 turns 시뮬레이션
- 모든 기능 테스트 가능

### 모드 2: 상세 설정 (사용자 입력)

```bash
python main.py --init
```

프롬프트에서 다음을 입력:
- 시작 연도: 1900
- 종료 연도: 1920
- 초기 인구: 100
- 지리적 배경: 한반도의 산촌 마을
- 주인공 수: 5

### 모드 3: 데모 실행 (검증)

```bash
python demo.py
```

- 모든 기능 테스트
- 10초 안에 완료
- 오류 확인용

---

## 💡 무엇이 포함되어 있나?

### ✅ 완료된 기능

- **Hybrid AI 아키텍처**: LLM(창의성) + Code(계산) 자율 선택
- **LMStudio 통합**: Gemma-3-9B 로컬 LLM 지원
- **8-Phase 턴 시스템**: 완전한 오케스트레이션
- **10개 Agent**: 각각 다른 역할 수행
- **메모리 최적화**: LRU 캐시, 데이터 압축
- **그래프 기반 관계**: Entity 관계, 인과관계, 계보 추적
- **자동 데이터 저장**: JSON 형식 결과
- **체크포인트/복구**: 언제든지 재개 가능

### 🔧 기술 스택

```
Python 3.8+
├── LMStudio (Gemma-3-9B)
├── NetworkX (그래프)
├── NumPy (수치 계산)
├── YAML (설정)
└── JSON (데이터)
```

---

## 🚀 성능 기대값

**RTX 3090 x2 기준**

| 시뮬레이션 | 시간 | 메모리 | Entities |
|----------|------|--------|----------|
| 20년 | 2-5분 | 25GB | 5-10명 |
| 100년 | 30-45분 | 35GB | 50-100명 |
| 데모 | 10초 | 2GB | - |

---

## ⚠️ 문제 해결 (5분)

### "Cannot connect to localhost:1234"
→ LMStudio 서버가 실행 중인지 확인

### "CUDA out of memory"
→ config/lmstudio_config.yaml에서 max_concurrent_requests를 1로 변경

### "ModuleNotFoundError"
→ `pip install requests numpy networkx pyyaml` 실행

더 자세한 내용은 `EXECUTION_GUIDE.md` 참고

---

## 📋 체크리스트

시뮬레이션을 실행하기 전에 확인하세요:

- [ ] Python 3.8+ 설치
- [ ] LMStudio 설치
- [ ] Gemma-3-9B 모델 다운로드
- [ ] `pip install requests numpy networkx pyyaml` 실행
- [ ] LMStudio 서버 시작 준비
- [ ] 이 디렉토리가 `C:\Users\sbs\GoogleDrive\causal_simulation_engine`인지 확인

---

## 🎓 작동 원리 (간단한 설명)

```
1. LMStudio 서버가 실행됨
   ↓
2. 시뮬레이션 엔진이 시작됨
   ↓
3. 매 턴마다:
   a) 세계 상태 계산 (Code Agent)
   b) Entity별 생각 생성 (LLM Agent)
   c) 생각을 행동으로 변환 (Code Agent)
   d) 충돌 해결 (LLM + Code)
   e) 결과 저장
   ↓
4. 모든 턴 완료
   ↓
5. 결과를 JSON으로 저장
```

모든 것이 자동으로 작동합니다!

---

## 🎯 다음 단계

### 지금 바로
1. LMStudio 서버 시작
2. `python main.py --init-simple` 실행
3. 결과 폴더에서 JSON 파일 확인

### 완료 후
1. Entity 정보 확인
2. Turn별 이벤트 분석
3. 세계 상태 변화 추적

### 향후 (선택사항)
1. 타임라인/연대기 생성
2. 가계도 시각화
3. 인과 경로 분석
4. 웹 대시보드

---

## 🆘 도움이 필요하신가요?

### 빠른 질문
- `QUICK_START.txt` - 가장 간단한 가이드
- `EXECUTION_GUIDE.md` - 상세한 실행 방법

### 설정 문제
- `LMSTUDIO_SETUP.md` - LMStudio 설치 및 설정
- `PROJECT_STATUS.md` - 성능 최적화 팁

### 기술 세부사항
- `IMPLEMENTATION_GUIDE.md` - 아키텍처 설명
- `README_UPDATED.md` - 전체 기능 설명

---

## 🎉 준비 완료!

모든 것이 준비되어 있습니다. 이제:

```bash
# 터미널 1에서:
lmstudio start --model gemma-3-9b --port 1234

# 터미널 2에서:
cd C:\Users\sbs\GoogleDrive\causal_simulation_engine
python main.py --init-simple
```

**시뮬레이션을 시작하세요!** 🚀

---

### 정보
- **프로젝트**: 인과추론 시뮬레이션 엔진
- **상태**: ✅ 완성 및 테스트 완료
- **마지막 업데이트**: 2024-12-16
- **다음 명령**: `python main.py --init-simple` 또는 `run_simulation.bat`

**모든 기능이 준비되어 있습니다. 지금 바로 시작하세요!**
