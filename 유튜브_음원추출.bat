@echo off
chcp 65001 > nul
title YouTube MP3 다운로드

REM Python 설치 확인
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python이 설치되어 있지 않습니다.
    echo 🔗 https://python.org 에서 Python을 설치해주세요.
    pause
    exit /b 1
)

REM 프로그램 실행
python "%~dp0youtube_mp3_downloader.py"