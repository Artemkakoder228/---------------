import sys
import subprocess

subprocess.check_call([sys.executable, "-m", "pip", "install", "-U", "yt-dlp"])

import yt_dlp

video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

ydl_opts = {
    "noplaylist": True,
    "format": "bestvideo+bestaudio/best",
    "merge_output_format": "mp4",
    "ffmpeg_location": "auto" 
}

with yt_dlp.YoutubeDL(ydl_opts) as ydl:
    ydl.download([video_url])

print("✅ Відео з аудіо завантажено успішно!")