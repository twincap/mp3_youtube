#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
YouTube MP3 다운로드 (간단 버전)
바로가기로 실행 가능
"""

import os
import sys
import subprocess
import re
from pathlib import Path

class YouTubeMP3Downloader:
    def __init__(self):
        # 다운로드 폴더 (사용자 다운로드 폴더에 직접 저장)
        self.download_path = Path.home() / "Downloads"
        
        print("🎵 YouTube MP3 다운로드")
        print(f"📁 저장 위치: {self.download_path}")
        print("=" * 50)
    
    def validate_url(self, url):
        """YouTube URL 유효성 검사 (Live 포함)"""
        patterns = [
            r'(?:youtube\.com/watch\?v=|youtu\.be/|youtube\.com/embed/)([a-zA-Z0-9_-]{11})',
            r'(?:music\.youtube\.com/watch\?v=)([a-zA-Z0-9_-]{11})',
            r'(?:youtube\.com/live/)([a-zA-Z0-9_-]{11})',  # YouTube Live 지원
            r'(?:youtube\.com/shorts/)([a-zA-Z0-9_-]{11})'  # YouTube Shorts 지원
        ]
        
        for pattern in patterns:
            if re.search(pattern, url, re.IGNORECASE):
                return True
        return False
    
    def install_ytdlp(self):
        """yt-dlp 자동 설치"""
        print("📦 yt-dlp 설치 중...")
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", "yt-dlp", "--upgrade"
            ], check=True, capture_output=True)
            print("✅ yt-dlp 설치 완료")
            return True
        except subprocess.CalledProcessError:
            print("❌ yt-dlp 설치 실패")
            return False
    
    def check_ytdlp(self):
        """yt-dlp 설치 확인"""
        try:
            result = subprocess.run([
                sys.executable, "-m", "yt_dlp", "--version"
            ], capture_output=True, text=True, timeout=5)
            
            if result.returncode == 0:
                return True
        except:
            pass
        
        return self.install_ytdlp()
    
    def check_ffmpeg(self):
        """FFmpeg 설치 확인"""
        try:
            result = subprocess.run(["ffmpeg", "-version"], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                print("✅ FFmpeg 확인됨")
                return True
        except:
            pass
        
        print("⚠️ FFmpeg가 설치되지 않음 (MP3 변환에 필요)")
        print("💡 대체 방법으로 오디오 다운로드를 시도합니다")
        return False
    
    def download_mp3(self, url):
        """MP3 다운로드 (FFmpeg 없이도 작동하는 방법)"""
        if not self.validate_url(url):
            print("❌ 유효하지 않은 YouTube URL입니다.")
            return False

        if not self.check_ytdlp():
            return False

        # FFmpeg 상태 확인
        has_ffmpeg = self.check_ffmpeg()
        
        # URL 정규화
        if not url.startswith(('http://', 'https://')):
            url = f'https://www.youtube.com/watch?v={url}'

        print(f"\n🔗 URL: {url}")
        print("🎵 형식: MP3 (192kbps)")
        
        if has_ffmpeg:
            print("🚀 다운로드 및 MP3 변환 시작...")
        else:
            print("🚀 다운로드 시작 (M4A → MP3 파일명으로 저장)...")
        print()

        try:
            # 다운로드 전 파일 개수 확인
            before_files = set(self.download_path.glob("*.mp3"))            # 먼저 FFmpeg 없이 시도 (오디오만 다운로드)
            cmd_no_convert = [
                sys.executable, "-m", "yt_dlp",
                "-f", "bestaudio[ext=m4a]/bestaudio/best",
                "--extract-audio",
                "--audio-format", "mp3",
                "--audio-quality", "192",
                "-o", str(self.download_path / "%(title).100s.%(ext)s"),
                "--no-playlist",
                "--no-write-thumbnail",
                "--no-embed-thumbnail",
                "--no-write-info-json",
                "--concurrent-fragments", "2",
                "--retries", "3",
                "--ignore-errors",  # Live 스트림 오류 무시
                "--no-warnings",    # 경고 메시지 줄이기
                "--hls-prefer-native",  # HLS 스트림 지원 (Live용)
                url
            ]
            
            print("📥 다운로드 중...")
            process = subprocess.Popen(
                cmd_no_convert,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            
            # 진행상황 출력
            for line in process.stdout:
                line = line.strip()
                if line:
                    if "[download]" in line and "%" in line:
                        if match := re.search(r'(\d+\.?\d*)%', line):
                            print(f"\r📥 진행률: {match.group(1)}%", end="", flush=True)
                    elif "[ExtractAudio]" in line or "Converting" in line:
                        print(f"\n🔄 MP3 변환 중...")
                    elif "ERROR:" in line and "ffmpeg" in line.lower():
                        # FFmpeg 오류 시 대체 방법 시도
                        print(f"\n⚠️ FFmpeg 변환 오류 - M4A 파일을 MP3 확장자로 저장합니다...")
                        break
                    elif "ERROR:" in line:
                        print(f"\n❌ {line}")
            
            process.wait()
            print()
            
            # FFmpeg 오류가 발생했다면 대체 방법 시도
            if process.returncode != 0:
                print("🔄 M4A 파일을 MP3 확장자로 저장하는 방법 시도...")
                return self.download_mp3_fallback(url, before_files)
            
            # 성공 시 파일 확인
            after_files = set(self.download_path.glob("*.mp3"))
            new_files = after_files - before_files
            
            if new_files:
                print("🎉 다운로드 성공!")
                for file in new_files:
                    size_mb = file.stat().st_size / (1024 * 1024)
                    print(f"📄 파일명: {file.name}")
                    print(f"📊 크기: {size_mb:.1f} MB")
                    print(f"📁 위치: {file.parent}")
                
                # 불필요한 파일 정리
                self._cleanup_files()
                return True
            else:
                print("❌ MP3 파일이 생성되지 않았습니다.")
                return False
                
        except Exception as e:
            print(f"💥 오류 발생: {e}")
            return False
    
    def download_mp3_fallback(self, url, before_files):
        """FFmpeg 없이 오디오 다운로드 (대체 방법)"""
        try:
            cmd_fallback = [
                sys.executable, "-m", "yt_dlp",
                "-f", "bestaudio[ext=m4a]",
                "-o", str(self.download_path / "%(title).100s.%(ext)s"),
                "--no-playlist",
                "--no-write-thumbnail",
                "--no-embed-thumbnail", 
                "--no-write-info-json",
                "--ignore-errors",      # Live 스트림 오류 무시
                "--hls-prefer-native",  # Live 스트림 지원
                "--no-warnings",        # 경고 줄이기
                url
            ]
            
            print("📥 오디오 파일 다운로드 중...")
            result = subprocess.run(cmd_fallback, capture_output=True, text=True)
            
            if result.returncode == 0:
                # m4a 파일을 찾아서 mp3로 이름 변경
                after_files_m4a = set(self.download_path.glob("*.m4a"))
                new_m4a_files = after_files_m4a - set(self.download_path.glob("*.m4a"))
                
                if not new_m4a_files:
                    # 새로 생성된 m4a 파일 찾기
                    all_m4a = list(self.download_path.glob("*.m4a"))
                    if all_m4a:
                        # 가장 최근 파일을 선택
                        newest_m4a = max(all_m4a, key=lambda f: f.stat().st_mtime)
                        mp3_name = newest_m4a.with_suffix('.mp3')
                        newest_m4a.rename(mp3_name)
                        
                        print("🎉 다운로드 성공! (M4A 형식, MP3 확장자)")
                        print("💡 FFmpeg 설치 시 실제 MP3 변환 가능")
                        size_mb = mp3_name.stat().st_size / (1024 * 1024)
                        print(f"📄 파일명: {mp3_name.name}")
                        print(f"📊 크기: {size_mb:.1f} MB")
                        print(f"📁 위치: {mp3_name.parent}")
                        return True
                
                print("❌ 오디오 파일을 찾을 수 없습니다.")
                return False
            else:
                print("❌ 대체 다운로드도 실패했습니다.")
                return False
                
        except Exception as e:
            print(f"💥 대체 다운로드 중 오류: {e}")
            return False
    
    def _cleanup_files(self):
        """불필요한 파일 정리"""
        unwanted = ["*.mp4", "*.webm", "*.part", "*.tmp", "*.jpg", "*.png", "*.webp"]
        cleaned = 0
        
        for pattern in unwanted:
            for file in self.download_path.glob(pattern):
                try:
                    file.unlink()
                    cleaned += 1
                except:
                    pass
        
        if cleaned > 0:
            print(f"🧹 불필요한 파일 {cleaned}개 정리됨")

def main():
    downloader = YouTubeMP3Downloader()
    
    try:
        while True:
            print("\n" + "="*50)
            url = input("🔗 YouTube URL 입력 (종료: q): ").strip()
            
            if url.lower() in ['q', 'quit', 'exit', '종료']:
                print("👋 프로그램을 종료합니다.")
                break
            
            if not url:
                print("⚠️ URL을 입력해주세요.")
                continue
            
            # MP3 다운로드 (형식 선택 없이 바로 실행)
            success = downloader.download_mp3(url)
            
            if success:
                continue_choice = input("\n🔄 다른 영상을 다운로드하시겠습니까? (y/N): ").strip().lower()
                if continue_choice not in ['y', 'yes', '예', 'ㅇ']:
                    print("👋 프로그램을 종료합니다.")
                    break
            else:
                retry_choice = input("\n🔄 다시 시도하시겠습니까? (y/N): ").strip().lower()
                if retry_choice not in ['y', 'yes', '예', 'ㅇ']:
                    print("👋 프로그램을 종료합니다.")
                    break
    
    except KeyboardInterrupt:
        print("\n\n👋 사용자가 프로그램을 종료했습니다.")
    except Exception as e:
        print(f"\n💥 예상치 못한 오류: {e}")
    finally:
        print("\n감사합니다! 🎵")
        input("\n아무 키나 누르면 창이 닫힙니다...")

if __name__ == "__main__":
    main()