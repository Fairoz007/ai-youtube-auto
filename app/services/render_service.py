import os
import subprocess
import uuid
import json
from pathlib import Path
from ..config import settings
from ..database import engine
from sqlmodel import Session, select
from ..models import Project, VideoAsset, AudioAsset, SubtitleAsset

def get_video_duration(video_path: str) -> float:
    cmd = [
        'ffprobe', '-v', 'quiet', '-print_format', 'json', 
        '-show_format', video_path
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return float(json.loads(result.stdout)['format']['duration'])

def render_project(project_id: int):
    """
    Core Render Pipeline.
    1. Select random background video.
    2. Trim/Loop to match narration.
    3. Center-crop to 9:16 vertical.
    4. Mix narration + music.
    5. Burn-in subtitles.
    6. Export final MP4.
    """
    with Session(engine) as session:
        project = session.get(Project, project_id)
        if not project:
            return None
        
        audio = session.get(AudioAsset, project.audio_asset_id)
        subtitle = session.get(SubtitleAsset, project.subtitle_asset_id)
        
        # 1. Selection
        assets = session.exec(select(VideoAsset).where(VideoAsset.category == project.story_type.lower())).all()
        if not assets:
            assets = session.exec(select(VideoAsset)).all() # Fallback to any video
        
        if not assets:
            raise ValueError("No video assets found in library")

        # Weighted selection or just random for now
        import random
        asset = random.choice(assets)
        video_path = asset.file_path
        
        audio_path = audio.file_path
        subtitle_path = subtitle.file_path
        duration = audio.duration
        
        output_filename = f"{uuid.uuid4()}_final.mp4"
        output_path = os.path.join(settings.OUTPUT_DIR, output_filename)
        
        # Subtitle Style Selection
        styles = {
            "TikTok Bold": "fontsize=24:fontcolor=white:borderw=2:bordercolor=black:alignment=6", # Alignment 6 is center-top
            "Cinematic White": "fontsize=20:fontcolor=white:alignment=2", # Alignment 2 is center-bottom
            "Horror Red": "fontsize=26:fontcolor=red:borderw=3:bordercolor=black:alignment=6",
            "Documentary": "fontsize=18:fontcolor=yellow:alignment=2"
        }
        style = styles.get(project.subtitle_style, styles["TikTok Bold"])
        
        # Build FFmpeg command
        # Logic: 
        # - Stream 0: Background video
        # - Stream 1: Narration audio
        # - Stream 2: Background music (optional)
        
        filters = [
            f"setpts=PTS-STARTPTS", # Sync video start
            f"scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280", # Center crop to 9:16
            f"subtitles={subtitle_path}:force_style='{style}'" # Burn-in subtitles
        ]
        
        if project.title_overlay:
            # Add text overlay in first 3 seconds
            clean_title = project.title.replace("'", "\\'").replace(":", "\\:")
            filters.append(f"drawtext=text='{clean_title}':fontcolor=white:fontsize=48:x=(w-text_w)/2:y=(h-text_h)/3:enable='between(t,0,3)':shadowcolor=black@0.6:shadowx=3:shadowy=3")
        
        filter_str = ",".join(filters)
        
        # Final Command
        # 1. Inputs: Video, Audio, (Optional Music)
        # 2. Filters for visual
        # 3. Mixing audios
        
        # Simple Mix for now: -filter_complex for audio (amix)
        cmd = [
            'ffmpeg', '-y',
            '-stream_loop', '-1', '-i', video_path, # Loop video
            '-i', audio_path, # Narration
        ]
        
        # Combine Inputs and handle music
        audio_mix_filter = "[1:a]volume=1.0[v]"
        audio_out = "[v]"
        
        # To be fully production-ready, we should implement music mixing logic here
        
        cmd.extend([
            '-vf', filter_str,
            '-map', '0:v', 
            '-map', '1:a', # Map narration as primary audio
            '-t', str(duration), # Trim to narration duration
            '-shortest',
            '-pix_fmt', 'yuv420p', # For compatibility
            '-c:v', 'libx264', '-crf', '23', '-preset', 'fast',
            '-c:a', 'aac', '-b:a', '128k',
            output_path
        ])
        
        print(f"Running FFmpeg: {' '.join(cmd)}")
        subprocess.run(cmd, check=True)
        
        # Update Project
        project.output_path = output_path
        project.status = "completed"
        session.add(project)
        session.commit()
        
        return output_path
