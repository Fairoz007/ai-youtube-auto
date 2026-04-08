import os
import uuid
from faster_whisper import WhisperModel
from ..config import settings

def format_timestamp(seconds: float) -> str:
    """Format seconds into SRT timestamp format (HH:MM:SS,mmm)"""
    td = float(seconds)
    hours = int(td // 3600)
    minutes = int((td % 3600) // 60)
    secs = int(td % 60)
    millis = int((td % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"

def generate_subtitles(audio_path: str) -> dict:
    """
    Generates subtitles using faster-whisper.
    """
    subtitle_id = uuid.uuid4()
    srt_filename = f"{subtitle_id}.srt"
    srt_path = os.path.join(settings.SUBTITLES_DIR, srt_filename)
    
    # Initialize model (downloads on first use or uses cached)
    # Using 'base' model for a good balance of speed and accuracy
    model = WhisperModel("base", device="cpu", compute_type="int8")
    
    segments, info = model.transcribe(audio_path, beam_size=5)
    
    subtitles_json = []
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, segment in enumerate(segments, start=1):
            start_time = format_timestamp(segment.start)
            end_time = format_timestamp(segment.end)
            text = segment.text.strip()
            
            # Write SRT format
            f.write(f"{i}\n{start_time} --> {end_time}\n{text}\n\n")
            
            subtitles_json.append({
                "index": i,
                "start": segment.start,
                "end": segment.end,
                "text": text
            })
            
    return {
        "file_path": srt_path,
        "json": subtitles_json
    }
