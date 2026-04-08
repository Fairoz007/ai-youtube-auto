import os
import uuid
from faster_whisper import WhisperModel
from ..config import settings

def generate_subtitles(audio_path: str) -> dict:
    """
    Generate timestamps and .srt file from narration audio using Faster-Whisper.
    """
    model_size = "base"  # Use "large-v3" for better quality or "base" for speed
    
    # Run Whisper
    print(f"Loading Whisper model '{model_size}'...")
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    
    segments, info = model.transcribe(audio_path, beam_size=5, word_timestamps=True)
    
    # Process segments
    subtitle_id = uuid.uuid4()
    srt_filename = f"{subtitle_id}.srt"
    srt_path = os.path.join(settings.SUBTITLES_DIR, srt_filename)
    
    subtitle_list = []
    
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, segment in enumerate(segments):
            start = segment.start
            end = segment.end
            text = segment.text.strip()
            
            # Format time for SRT (HH:MM:SS,mmm)
            def format_time(seconds):
                hours = int(seconds // 3600)
                minutes = int((seconds % 3600) // 60)
                secs = int(seconds % 60)
                millis = int((seconds % 1) * 1000)
                return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
            
            f.write(f"{i+1}\n")
            f.write(f"{format_time(start)} --> {format_time(end)}\n")
            f.write(f"{text}\n\n")
            
            subtitle_list.append({
                "index": i+1,
                "start": start,
                "end": end,
                "text": text
            })
            
    return {
        "file_path": srt_path,
        "json": subtitle_list
    }
