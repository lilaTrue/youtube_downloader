#!/usr/bin/env python3
"""
YouTube Video Downloader - Interactive CLI Script
Author: Cline
Description: Python script to download YouTube videos with interactive CLI interface
"""

import os
import sys
import argparse
from pathlib import Path
import yt_dlp

class YouTubeDownloader:
    def __init__(self):
        self.output_dir = Path.home() / "Downloads" / "YouTube"
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def download_video(self, url, format_choice='best'):
        """
        Download a YouTube video
        """
        try:
            print(f"🔍 Analyzing URL: {url}")

            # yt-dlp configuration
            ydl_opts = {
                'outtmpl': str(self.output_dir / '%(title)s.%(ext)s'),
                'progress_hooks': [self.progress_hook],
            }

            # Format selection
            if format_choice == 'best':
                ydl_opts['format'] = 'best'
            elif format_choice == 'audio':
                ydl_opts.update({
                    'format': 'bestaudio/best',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                })
            elif format_choice.startswith('res_'):
                resolution = format_choice.split('_')[1]
                ydl_opts['format'] = f'best[height<={resolution}]'

            # Download
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                print(f"📹 Title: {info['title']}")
                print(f"👤 Channel: {info['uploader']}")
                print(f"⏱️ Duration: {info['duration']} seconds")
                print(f"👁️ Views: {info['view_count']}")

                confirm = input("Do you want to download this video? (y/n): ").lower()
                if confirm == 'y':
                    ydl.download([url])
                    print(f"✅ Download completed in: {self.output_dir}")
                else:
                    print("❌ Download cancelled")

        except Exception as e:
            print(f"❌ Error during download: {str(e)}")

    def progress_hook(self, d):
        """Hook to display progress"""
        if d['status'] == 'downloading':
            percent = d.get('_percent_str', '0%')
            speed = d.get('_speed_str', 'N/A')
            eta = d.get('_eta_str', 'N/A')
            print(f"\r📥 Downloading: {percent} at {speed} (ETA: {eta})", end='', flush=True)
        elif d['status'] == 'finished':
            print("\n✅ Download finished, converting...")

    def list_formats(self, url):
        """
        List available formats for a video
        """
        try:
            print(f"🔍 Getting formats for: {url}")

            ydl_opts = {
                'listformats': True,
                'quiet': True,
            }

            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.extract_info(url, download=False)

        except Exception as e:
            print(f"❌ Error: {str(e)}")

    def interactive_mode(self):
        """
        Interactive mode for URL input
        """
        print("🎬 Welcome to the YouTube Downloader Interactive")
        print("=" * 50)

        while True:
            print("\nOptions:")
            print("1. Download video (best quality)")
            print("2. Download as MP3 audio")
            print("3. Download with resolution choice")
            print("4. List available formats")
            print("5. Change output directory")
            print("6. Exit")

            choice = input("\nYour choice (1-6): ").strip()

            if choice == '6':
                print("👋 Goodbye!")
                break

            elif choice in ['1', '2', '3', '4']:
                url = input("Enter YouTube URL: ").strip()
                if not url:
                    print("❌ Empty URL")
                    continue

                if choice == '1':
                    self.download_video(url, 'best')
                elif choice == '2':
                    self.download_video(url, 'audio')
                elif choice == '3':
                    print("Available resolutions: 360p, 480p, 720p, 1080p")
                    res = input("Choose resolution (e.g., 720): ").strip()
                    if res in ['360', '480', '720', '1080']:
                        self.download_video(url, f'res_{res}')
                    else:
                        print("❌ Invalid resolution")
                elif choice == '4':
                    self.list_formats(url)

            elif choice == '5':
                new_dir = input("New output directory: ").strip()
                if new_dir:
                    self.output_dir = Path(new_dir).expanduser()
                    self.output_dir.mkdir(parents=True, exist_ok=True)
                    print(f"📁 Directory changed: {self.output_dir}")
                else:
                    print("❌ Empty directory")

            else:
                print("❌ Invalid choice")

def main():
    parser = argparse.ArgumentParser(description='YouTube Video Downloader')
    parser.add_argument('url', nargs='?', help='YouTube URL to download')
    parser.add_argument('-f', '--format', choices=['best', 'audio', '360', '480', '720', '1080'],
                       default='best', help='Download format')
    parser.add_argument('-o', '--output', help='Output directory')
    parser.add_argument('-i', '--interactive', action='store_true',
                       help='Interactive mode')

    args = parser.parse_args()

    # Dependency check
    try:
        import yt_dlp
    except ImportError:
        print("❌ yt-dlp is not installed.")
        print("Install it with: pip install yt-dlp")
        sys.exit(1)

    downloader = YouTubeDownloader()

    # Output directory configuration
    if args.output:
        downloader.output_dir = Path(args.output).expanduser()
        downloader.output_dir.mkdir(parents=True, exist_ok=True)

    print(f"📁 Output directory: {downloader.output_dir}")

    if args.interactive or not args.url:
        downloader.interactive_mode()
    else:
        format_choice = args.format
        if format_choice in ['360', '480', '720', '1080']:
            format_choice = f'res_{format_choice}'

        downloader.download_video(args.url, format_choice)

if __name__ == "__main__":
    main()
