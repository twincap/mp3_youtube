@echo off
chcp 65001 > nul
title YouTube 음원 추출기 (CMD)
color 0A

echo.
echo ╔═══════════════════════════════════════════════╗
echo ║          YouTube 음원 추출기 (CMD)             ║
echo ╚═══════════════════════════════════════════════╝
echo.

REM Python 설치 확인
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python이 설치되어 있지 않습니다.
    echo.
    echo 🔗 https://python.org 에서 Python을 설치해주세요.
    echo.
    pause
    exit /b 1
)

echo ✅ Python 확인됨
echo 🚀 음원 추출기를 시작합니다...
echo.

REM 프로그램 실행
python youtube_audio_extractor.py

echo.
echo 프로그램이 종료되었습니다.
pause