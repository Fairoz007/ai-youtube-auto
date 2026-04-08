import os
from .worker import celery_app
from ..database import engine
from sqlmodel import Session, select
from ..models import Project, AudioAsset, SubtitleAsset, RenderJob, UploadJob
from ..services.script_service import generate_story_script
from ..services.voice_service import generate_voice, get_audio_duration
from ..services.subtitle_service import generate_subtitles
from ..services.render_service import render_project
from datetime import datetime

@celery_app.task(name="generate_script_task")
def generate_script_task(project_id: int):
    with Session(engine) as session:
        project = session.get(Project, project_id)
        if not project: return
        
        project.status = "script_generating"
        session.add(project)
        session.commit()
        
        script = generate_story_script("", project.story_type, project.duration)
        project.script = script
        project.status = "script_generated"
        session.add(project)
        session.commit()
        return script

@celery_app.task(name="generate_voice_task")
def generate_voice_task(project_id: int):
    with Session(engine) as session:
        project = session.get(Project, project_id)
        if not project or not project.script: return
        
        project.status = "voice_generating"
        session.add(project)
        session.commit()
        
        audio_path = generate_voice(project.script, project.selected_voice)
        duration = get_audio_duration(audio_path)
        
        audio = AudioAsset(project_id=project_id, file_path=audio_path, duration=duration)
        session.add(audio)
        session.commit()
        
        project.audio_asset_id = audio.id
        project.status = "voice_generated"
        session.add(project)
        session.commit()
        return audio_path

@celery_app.task(name="generate_subtitles_task")
def generate_subtitles_task(project_id: int):
    with Session(engine) as session:
        project = session.get(Project, project_id)
        if not project or not project.audio_asset_id: return
        
        audio = session.get(AudioAsset, project.audio_asset_id)
        
        project.status = "subtitle_generating"
        session.add(project)
        session.commit()
        
        result = generate_subtitles(audio.file_path)
        
        subtitle = SubtitleAsset(
            project_id=project_id, 
            file_path=result["file_path"], 
            subtitle_json=result["json"]
        )
        session.add(subtitle)
        session.commit()
        
        project.subtitle_asset_id = subtitle.id
        project.status = "subtitle_generated"
        session.add(project)
        session.commit()
        return result["file_path"]

@celery_app.task(name="render_video_task")
def render_video_task(project_id: int):
    with Session(engine) as session:
        project = session.get(Project, project_id)
        if not project: return
        
        # Check dependencies
        if not project.script: generate_script_task(project_id)
        if not project.audio_asset_id: generate_voice_task(project_id)
        if not project.subtitle_asset_id: generate_subtitles_task(project_id)
        
        # Refresh project state
        session.refresh(project)
        
        job = RenderJob(project_id=project_id, status="processing", started_at=datetime.utcnow())
        session.add(job)
        session.commit()
        
        try:
            output_path = render_project(project_id)
            job.status = "completed"
            job.completed_at = datetime.utcnow()
            job.output_path = output_path
            session.add(job)
            session.commit()
            
            if project.auto_upload:
                upload_to_youtube_task.delay(project_id)
                
            return output_path
        except Exception as e:
            job.status = "failed"
            job.error_message = str(e)
            project.status = "failed"
            session.add(job)
            session.add(project)
            session.commit()
            raise e

@celery_app.task(name="upload_to_youtube_task")
def upload_to_youtube_task(project_id: int):
    # Placeholder for YouTube Data API upload logic
    print(f"Uploading project {project_id} to YouTube...")
    # In practice: Call youtube_service.upload_to_youtube(project_id)
    return "Uploaded (placeholder)"
