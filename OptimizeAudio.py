import os
import subprocess
import imageio_ffmpeg

# Get the bundled ffmpeg executable path
ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()

files_to_convert = [
    ("brown_noise.wav", "brown_noise.m4a"),
    ("evening_wind.wav", "evening_wind.m4a")
]

for src, dest in files_to_convert:
    if os.path.exists(src):
        # Convert to high-quality AAC (192 kbps) with clean stereo metadata
        cmd = [
            ffmpeg_exe,
            "-y",               # Overwrite if exists
            "-i", src,          # Input WAV file
            "-c:a", "aac",      # AAC audio codec (optimal for iOS & Android)
            "-b:a", "192k",     # 192 kbps bitrate (transparent audio quality)
            dest
        ]
        subprocess.run(cmd, check=True)
        
        wav_size = os.path.getsize(src) / (1024 * 1024)
        m4a_size = os.path.getsize(dest) / (1024 * 1024)
        print(f"Converted {src} ({wav_size:.2f} MB) -> {dest} ({m4a_size:.2f} MB)")
    else:
        print(f"Error: {src} not found in directory.")