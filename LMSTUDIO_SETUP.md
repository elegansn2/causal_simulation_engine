# LMStudio 로컬 LLM 설정 가이드

이 가이드는 **RTX 3090 x2**에서 **LMStudio + Gemma3**를 구동하여 시뮬레이션 엔진을 실행하는 방법을 설명합니다.

## 전제 조건

- **GPU**: RTX 3090 x2 (총 48GB VRAM)
- **LMStudio**: 최신 버전 설치
- **Python**: 3.8+
- **인터넷**: 모델 다운로드용 (초기 1회만)

## 1단계: LMStudio 설치

### Windows
1. [LMStudio 다운로드](https://lmstudio.ai/)에서 Windows 버전 설치
2. 설치 경로: `C:\Program Files\LM Studio`
3. LMStudio 실행

### macOS/Linux
```bash
# Homebrew (macOS)
brew install lmstudio

# 또는 직접 다운로드
# https://lmstudio.ai/
```

## 2단계: Gemma3 모델 다운로드

### LMStudio GUI를 통한 다운로드

1. LMStudio 실행
2. 좌측 메뉴에서 "Search Models" 클릭
3. 검색창에 `gemma3` 입력
4. **Google Gemma 3** 선택 (또는 `gemma-3-9b` 또는 `gemma-3-27b`)
   - 9B: 더 빠름, 메모리 효율적 (권장)
   - 27B: 더 정확함, 더 많은 메모리 필요

5. 다운로드 클릭 (수 GB, 시간이 걸릴 수 있음)

### CLI를 통한 다운로드
```bash
# LMStudio CLI로 모델 다운로드 (있다면)
lmstudio pull gemma-3-9b
```

## 3단계: LMStudio 서버 시작

### 방법 1: GUI를 통한 시작 (권장)

1. LMStudio 좌측 메뉴에서 "Local Server" 클릭
2. 다운로드한 모델 선택
3. "Start Server" 버튼 클릭
4. 로그에서 다음 메시지 확인:
   ```
   Server started on http://localhost:1234
   ```

### 방법 2: CLI를 통한 시작

```bash
# 모델과 함께 서버 시작
lmstudio start --model gemma-3-9b --port 1234
```

### 방법 3: 자동 시작 스크립트

`run_lmstudio.bat` (Windows) 또는 `run_lmstudio.sh` (Unix) 생성:

```bash
#!/bin/bash
# run_lmstudio.sh
lmstudio start --model gemma-3-9b --port 1234 --no-browser
```

실행:
```bash
chmod +x run_lmstudio.sh
./run_lmstudio.sh
```

## 4단계: Python 환경 설정

### 필수 패키지 설치

```bash
cd C:\Users\sbs\GoogleDrive\causal_simulation_engine

# 필수 패키지
pip install requests numpy networkx

# 선택사항 (시각화)
pip install matplotlib networkx
```

### 요구사항 파일 생성

```bash
pip freeze > requirements.txt
```

## 5단계: 연결 테스트

### Python 스크립트로 테스트

```python
from infrastructure.llm_client import get_llm_client

# LMStudio 연결 테스트
client = get_llm_client()

# 간단한 요청 테스트
response = client.complete("안녕하세요. 당신은 누구입니까?", max_tokens=100)

print(f"상태: {response['status']}")
print(f"응답: {response['text']}")
print(f"토큰: {response.get('tokens', 'N/A')}")
```

실행:
```bash
python -c "
from infrastructure.llm_client import get_llm_client
client = get_llm_client()
response = client.complete('Test', max_tokens=50)
print(f'Status: {response[\"status\"]}')
"
```

### 웹 브라우저로 테스트

1. 브라우저 열기
2. `http://localhost:1234` 접속
3. LMStudio 대시보드 확인

## 6단계: 시뮬레이션 실행

### 기본 실행

```bash
cd C:\Users\sbs\GoogleDrive\causal_simulation_engine

# 새 시뮬레이션 (대화형)
python main.py --init

# 새 시뮬레이션 (기본 설정)
python main.py --init-simple
```

### LMStudio 없이 테스트 (더미 데이터)

LMStudio를 실행하지 않은 경우, 엔진은 자동으로 더미 데이터를 사용합니다:

```bash
# 설정에서 use_llm: false로 변경
# config/lmstudio_config.yaml 수정

python demo.py
```

## 성능 최적화

### GPU 메모리 최적화

```bash
# 환경 변수로 GPU 메모리 사용 제한
# Windows
set CUDA_VISIBLE_DEVICES=0,1
set CUDA_DEVICE_ORDER=PCI_BUS_ID

# Unix/macOS
export CUDA_VISIBLE_DEVICES=0,1
export CUDA_DEVICE_ORDER=PCI_BUS_ID
```

### LMStudio 서버 설정 최적화

LMStudio 시작 시:
- **GPU Layers**: 최대값으로 설정 (모두 GPU에서 처리)
- **Context Size**: 4096 (또는 8192)
- **Batch Size**: GPU 메모리에 따라 조정

## 트러블슈팅

### 연결 오류: "Cannot connect to http://localhost:1234"

**원인**: LMStudio 서버가 실행되지 않음

**해결**:
```bash
# 1. LMStudio가 설치되었는지 확인
which lmstudio  # Unix
where lmstudio  # Windows

# 2. 서버 수동 시작
lmstudio start --model gemma-3-9b --port 1234

# 3. 포트 확인
netstat -an | grep 1234  # Unix
netstat -an | findstr 1234  # Windows
```

### 메모리 부족 오류

**증상**: `CUDA out of memory` 또는 유사 오류

**해결**:
1. 더 작은 모델 사용 (`gemma-3-9b` → `gemma-3-2b` 또는 `phi-2`)
2. Context size 감소
3. Batch size 감소
4. 다른 애플리케이션 종료

### 느린 응답 속도

**원인**: GPU 활용도 문제 또는 모델 크기

**확인**:
```bash
# GPU 활용도 모니터링 (NVIDIA GPU)
nvidia-smi -l 1  # 1초마다 업데이트
```

**해결**:
1. LMStudio 설정에서 GPU Layers 최대화
2. 더 빠른 모델 사용
3. 병렬 요청 수 조정 (config에서 `max_concurrent_requests`)

### 응답이 JSON이 아님

**해결**:
1. `lmstudio_config.yaml`에서 `force_json: true` 확인
2. 모델이 JSON을 잘 생성하는지 수동 테스트
3. 프롬프트 개선

## 고급 설정

### 커스텀 모델 사용

`infrastructure/llm_client.py` 수정:

```python
from infrastructure.llm_client import LMStudioConfig, LMStudioClient

# 커스텀 설정
config = LMStudioConfig(
    model="phi-2",  # 또는 다른 모델
    temperature=0.8,
    max_tokens=1024
)

client = LMStudioClient(config)
```

### 여러 모델 병렬 사용

```python
# 경량 모델과 무거운 모델 동시 사용
light_client = LMStudioClient(LMStudioConfig(model="phi-2"))
heavy_client = LMStudioClient(LMStudioConfig(model="gemma-3-27b"))

# 빠른 응답: light_client 사용
# 정확한 응답: heavy_client 사용
```

### 모니터링

```bash
# LMStudio 로그 모니터링
tail -f ~/.lmstudio/logs/server.log  # Unix
Get-Content -Tail -f $env:USERPROFILE\.lmstudio\logs\server.log  # PowerShell
```

## 성능 벤치마크 (RTX 3090 x2 기준)

| 모델 | 토큰/초 | 메모리 | 추천 |
|------|--------|--------|------|
| Phi-2 (2.7B) | 80-100 | 6GB | 빠른 프로토타입 |
| Gemma 3 (9B) | 30-40 | 18GB | 권장 |
| Gemma 3 (27B) | 10-15 | 45GB | 높은 품질 |

## 도움말 및 리소스

- **LMStudio 공식**: https://lmstudio.ai/
- **Gemma 모델**: https://ai.google.dev/gemma
- **로컬 LLM 팁**: https://ollama.ai/
- **GPU 최적화**: https://developer.nvidia.com/

## 시작하기

준비 완료! 이제 다음 명령으로 시뮬레이션을 시작할 수 있습니다:

```bash
# 1. LMStudio 시작 (별도 터미널)
lmstudio start --model gemma-3-9b --port 1234

# 2. 시뮬레이션 실행 (다른 터미널)
cd C:\Users\sbs\GoogleDrive\causal_simulation_engine
python main.py --init-simple
```

LMStudio는 자동으로 GPU를 활용하여 빠른 응답을 제공합니다! 🚀

---

**주의**: 처음 실행 시 모델 로딩에 시간이 걸릴 수 있습니다. 로그에서 "Model loaded" 메시지를 기다리세요.
