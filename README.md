# 인과추론 시뮬레이션 엔진

## 개요
Hybrid AI Architecture (LLM + Autonomous Code Execution)를 기반으로 한 비결정적 인과추론 시뮬레이션 엔진입니다.

## 핵심 특징
- **Hybrid AI**: LLM(창의적 생성) + Code(계산/관리) 자율 선택
- **Non-Deterministic**: 매 실행마다 다른 결과 생성
- **Emergent**: 개별 Entity 행동에서 창발하는 예측 불가능한 현상
- **Non-Linear**: 복잡한 인과 관계 네트워크

## 디렉토리 구조
```
causal_simulation_engine/
├── agents/                 # Agent 구현체
│   ├── code_agents/       # Code 기반 Agent들
│   └── llm_agents/        # LLM 기반 Agent들
├── core/                  # 핵심 엔진
│   ├── simulation_engine.py
│   ├── turn_orchestrator.py
│   └── schemas.py
├── infrastructure/        # 인프라 (I/O, 메모리, 그래프)
│   ├── memory_manager.py
│   ├── disk_io_manager.py
│   ├── probability_engine.py
│   └── graph_manager.py
├── simulation/            # 시뮬레이션 인스턴스
│   └── [simulation_timestamp]/
└── config/               # 설정 파일
```

## 실행 방법
```bash
python main.py --init
# 또는
python main.py --resume checkpoint_id
```

## 구현 단계
1. ✓ 프로젝트 구조 생성
2. 🔄 Code Agents 구현
3. 🔄 LLM-Based Agents 구현
4. 🔄 Hybrid Agents 구현
5. 🔄 Turn 오케스트레이터 구현
6. 🔄 초기화 및 출력 시스템 구현
7. 🔄 테스트 및 검증
