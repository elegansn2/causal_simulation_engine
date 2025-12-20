@echo off
REM 인과추론 시뮬레이션 엔진 - Windows 실행 스크립트

setlocal enabledelayedexpansion

cd /d "%~dp0"

echo ============================================================
echo 인과추론 시뮬레이션 엔진 - 빠른 시작
echo ============================================================
echo.

REM Python 버전 확인
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python이 설치되지 않았습니다.
    echo         Python 3.8+ 을 설치하세요: https://www.python.org
    pause
    exit /b 1
)

echo [OK] Python 확인됨

REM 필요한 패키지 확인
echo.
echo [INFO] 필요한 패키지 확인 중...
python -c "import requests, numpy, networkx, yaml" >nul 2>&1
if errorlevel 1 (
    echo [WARNING] 필요한 패키지가 설치되지 않았습니다.
    echo.
    echo 다음 명령으로 설치하세요:
    echo   pip install requests numpy networkx pyyaml
    echo.
    set /p install="지금 설치하시겠습니까? (y/n): "
    if /i "!install!"=="y" (
        pip install requests numpy networkx pyyaml
    ) else (
        echo [ERROR] 필수 패키지 설치가 필요합니다.
        pause
        exit /b 1
    )
)
echo [OK] 패키지 확인 완료

REM LMStudio 서버 상태 확인
echo.
echo [INFO] LMStudio 서버 상태 확인 중...
for /f %%i in ('curl -s http://localhost:1234 ^>nul 2^>^&1 && echo 1 || echo 0') do set lmstudio_running=%%i

if "!lmstudio_running!"=="1" (
    echo [OK] LMStudio 서버가 실행 중입니다.
) else (
    echo [WARNING] LMStudio 서버가 실행 중이 아닙니다.
    echo.
    echo 다음을 선택하세요:
    echo   1. LMStudio 서버 시작 (별도 터미널)
    echo   2. LMStudio 없이 진행 (더미 데이터 사용)
    echo   3. 종료
    echo.
    set /p choice="선택 (1/2/3): "

    if "!choice!"=="1" (
        echo.
        echo [INFO] LMStudio 서버를 시작합니다...
        echo       (이 터미널은 서버가 시작될 때까지 기다립니다)
        echo.
        lmstudio start --model gemma-3-9b --port 1234
        if errorlevel 1 (
            echo [ERROR] LMStudio 시작 실패
            echo         LMStudio가 설치되었는지 확인하세요.
            pause
            exit /b 1
        )
    ) else if "!choice!"=="2" (
        echo [WARNING] LMStudio 없이 실행합니다.
        echo           config/lmstudio_config.yaml에서 use_llm: false 확인
    ) else (
        echo [INFO] 종료합니다.
        exit /b 0
    )
)

REM 시뮬레이션 실행 모드 선택
echo.
echo ============================================================
echo 시뮬레이션 실행 모드
echo ============================================================
echo.
echo [1] 빠른 시작 (기본 설정, 2-5분)
echo [2] 대화형 설정 (상세 설정)
echo [3] 기존 시뮬레이션 재개
echo [4] 데모 실행 (테스트)
echo [5] 종료
echo.
set /p mode="선택 (1-5): "

if "!mode!"=="1" (
    echo.
    echo [INFO] 빠른 시작으로 시뮬레이션을 시작합니다...
    python main.py --init-simple
) else if "!mode!"=="2" (
    echo.
    echo [INFO] 대화형 설정으로 시뮬레이션을 시작합니다...
    python main.py --init
) else if "!mode!"=="3" (
    echo.
    echo [INFO] 저장된 시뮬레이션 목록:
    python main.py --list
    echo.
    set /p simid="재개할 시뮬레이션 ID 입력: "
    python main.py --resume !simid!
) else if "!mode!"=="4" (
    echo.
    echo [INFO] 데모를 실행합니다...
    python demo.py
) else (
    echo [INFO] 종료합니다.
    exit /b 0
)

echo.
echo ============================================================
echo 시뮬레이션 완료!
echo ============================================================
echo.
echo 결과 위치: ./simulation/
echo 자세한 정보:
echo   - EXECUTION_GUIDE.md (실행 가이드)
echo   - README_UPDATED.md (기능 설명)
echo   - LMSTUDIO_SETUP.md (LMStudio 설정)
echo.

pause
