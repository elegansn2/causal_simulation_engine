# WSL 네트워크 자동 설정 스크립트
# 부팅 시 Task Scheduler로 실행

Write-Host "WSL 네트워크 설정 시작..."

# 1. Windows의 vEthernet (WSL) IP 주소 찾기
$wslIP = (Get-NetIPAddress -InterfaceAlias "vEthernet (WSL)" -AddressFamily IPv4).IPAddress

if (-not $wslIP) {
    # vEthernet (WSL)이 없으면 다른 방법 시도
    $wslIP = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object {
        $_.IPAddress -like "172.*" -or $_.IPAddress -like "169.254.*"
    } | Select-Object -First 1).IPAddress
}

Write-Host "Windows IP: $wslIP"

# 2. 방화벽 규칙 추가/업데이트
$ruleName1 = "LMStudio for WSL"
$ruleName2 = "OLLAMA for WSL"

# 기존 규칙 제거
Remove-NetFirewallRule -DisplayName $ruleName1 -ErrorAction SilentlyContinue
Remove-NetFirewallRule -DisplayName $ruleName2 -ErrorAction SilentlyContinue

# 새 규칙 추가
New-NetFirewallRule -DisplayName $ruleName1 -Direction Inbound -LocalPort 1234 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName $ruleName2 -Direction Inbound -LocalPort 11434 -Protocol TCP -Action Allow

Write-Host "방화벽 규칙 추가 완료"

# 3. IP 주소를 WSL에서 읽을 수 있는 파일에 저장
$wslPath = "\\wsl$\Ubuntu\home\user\causal_simulation_engine\.windows_ip"
if (Test-Path $wslPath) {
    $wslIP | Out-File -FilePath $wslPath -Encoding utf8 -NoNewline
    Write-Host "IP 주소 저장 완료: $wslPath"
} else {
    Write-Host "경고: WSL 경로에 접근할 수 없습니다. WSL이 실행 중인지 확인하세요."
    # 대체: 환경 변수로 저장
    [System.Environment]::SetEnvironmentVariable("WSL_HOST_IP", $wslIP, "User")
    Write-Host "환경 변수에 IP 저장: WSL_HOST_IP=$wslIP"
}

# 4. LMStudio와 OLLAMA가 올바른 주소에서 수신 대기하는지 확인
Write-Host ""
Write-Host "=== 설정 완료 ==="
Write-Host "Windows IP: $wslIP"
Write-Host "LMStudio: http://${wslIP}:1234"
Write-Host "OLLAMA: http://${wslIP}:11434"
Write-Host ""
Write-Host "LMStudio와 OLLAMA를 시작하세요."
