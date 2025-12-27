# WSL 네트워크 자동 설정 가이드

부팅할 때마다 Windows IP 주소가 변경되는 문제를 해결하는 가이드입니다.

## 🎯 문제점

- Windows 재부팅 시 WSL 네트워크 주소가 변경됨 (예: `169.254.125.182` → `172.18.176.1`)
- LMStudio와 OLLAMA에 WSL에서 접근할 수 없음
- 매번 수동으로 IP를 확인하고 설정해야 함

## ✅ 해결 방법: Task Scheduler 자동화

### 1단계: PowerShell 스크립트 Windows로 복사

WSL에서 실행:
```bash
# Windows의 C:\Scripts 디렉토리 생성 (PowerShell 관리자 권한에서)
# mkdir C:\Scripts

# 스크립트 복사
cp /home/user/causal_simulation_engine/scripts/setup_wsl_network.ps1 /mnt/c/Scripts/
```

### 2단계: Task Scheduler 작업 생성

**Windows에서 PowerShell (관리자 권한) 실행**:

```powershell
# Task Scheduler 작업 생성
$action = New-ScheduledTaskAction -Execute "PowerShell.exe" -Argument "-ExecutionPolicy Bypass -File C:\Scripts\setup_wsl_network.ps1"

# 트리거 1: 부팅 시
$trigger1 = New-ScheduledTaskTrigger -AtStartup

# 트리거 2: 네트워크 연결 시 (더 안정적)
$trigger2 = New-ScheduledTaskTrigger -AtLogon

# 설정
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable

# 작업 등록
Register-ScheduledTask -TaskName "WSL Network Setup" -Action $action -Trigger $trigger1,$trigger2 -Settings $settings -RunLevel Highest -Description "WSL에서 LMStudio/OLLAMA 접근을 위한 네트워크 설정"
```

### 3단계: 수동 실행 테스트

```powershell
# 스크립트 수동 실행
C:\Scripts\setup_wsl_network.ps1

# 또는 Task Scheduler에서 실행
Start-ScheduledTask -TaskName "WSL Network Setup"
```

### 4단계: WSL에서 확인

```bash
# IP 파일 확인
cat /home/user/causal_simulation_engine/.windows_ip

# 연결 테스트
python test_llm_direct.py
```

## 🔧 문제 해결

### 스크립트 실행 권한 오류
```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### WSL 경로 접근 불가
스크립트가 환경 변수 `WSL_HOST_IP`에 IP를 저장합니다. WSL에서:
```bash
echo $WSL_HOST_IP
```

### 방화벽 규칙 확인
```powershell
Get-NetFirewallRule -DisplayName "*WSL*"
```

## 📝 작동 원리

1. **부팅/로그온 시**: Task Scheduler가 스크립트 실행
2. **IP 감지**: Windows의 WSL 네트워크 어댑터 IP 자동 감지
3. **방화벽 설정**: 포트 1234(LMStudio), 11434(OLLAMA) 허용
4. **IP 저장**: `.windows_ip` 파일에 저장
5. **WSL 코드**: 저장된 IP를 읽어서 자동 연결

## 🎉 완료 후

이제 Windows를 재부팅해도:
- ✅ 자동으로 방화벽 규칙 업데이트
- ✅ WSL 코드가 올바른 IP 감지
- ✅ LMStudio와 OLLAMA에 자동 연결
