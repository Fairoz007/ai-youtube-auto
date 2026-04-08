from fastapi import FastAPI, Request, Depends, Form, File, UploadFile
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import Session, select, func
import uvicorn
from contextlib import asynccontextmanager

from .database import init_db, get_db
from .models import Project, VideoAsset, RenderJob, UploadJob
from .config import settings

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database
    init_db()
    yield

app = FastAPI(title="StoryShorts AI", lifespan=lifespan)

# Mount storage for static access (e.g. previewing videos)
app.mount("/storage", StaticFiles(directory=settings.STORAGE_DIR), name="storage")

templates = Jinja2Templates(directory="app/templates")

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request, db: Session = Depends(get_db)):
    # Get stats
    total_videos = db.exec(select(func.count(VideoAsset.id))).one()
    total_projects = db.exec(select(func.count(Project.id))).one()
    pending_renders = db.exec(select(func.count(RenderJob.id)).where(RenderJob.status == "queued")).one()
    total_uploaded = db.exec(select(func.count(UploadJob.id)).where(UploadJob.status == "completed")).one()
    
    # Get recent projects
    recent_projects = db.exec(select(Project).order_by(Project.created_at.desc()).limit(10)).all()
    
    stats = {
        "total_videos": total_videos,
        "total_projects": total_projects,
        "pending_renders": pending_renders,
        "total_uploaded": total_uploaded
    }
    
    return templates.TemplateResponse(
        request=request, 
        name="dashboard.html", 
        context={
            "title": "Dashboard",
            "active_page": "dashboard",
            "stats": stats,
            "recent_projects": recent_projects
        }
    )

@app.get("/projects/create", response_class=HTMLResponse)
async def create_project_page(request: Request, db: Session = Depends(get_db)):
    categories = ["horror", "mystery", "city-night", "airplane", "aesthetic", "random"]
    voices = ["Male Deep", "Female Soft", "Creepy Whisper", "Story Narrator"]
    subtitle_styles = ["TikTok Bold", "Cinematic White", "Horror Red", "Documentary"]
    
    return templates.TemplateResponse(
        request=request, 
        name="create_project.html", 
        context={
            "title": "Create New Project",
            "active_page": "projects",
            "categories": categories,
            "voices": voices,
            "subtitle_styles": subtitle_styles
        }
    )

@app.post("/projects/create")
async def create_project(
    title: str = Form(...),
    story_type: str = Form(...),
    duration: int = Form(...),
    category: str = Form(...),
    voice: str = Form(...),
    subtitle_style: str = Form(...),
    title_overlay: bool = Form(False),
    background_music: bool = Form(False),
    auto_upload: bool = Form(False),
    db: Session = Depends(get_db)
):
    project = Project(
        title=title,
        story_type=story_type,
        duration=duration,
        selected_voice=voice,
        subtitle_style=subtitle_style,
        title_overlay=title_overlay,
        background_music=background_music,
        auto_upload=auto_upload
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return RedirectResponse(url=f"/projects/{project.id}", status_code=303)

@app.get("/projects", response_class=HTMLResponse)
async def list_projects(request: Request, db: Session = Depends(get_db)):
    projects = db.exec(select(Project).order_by(Project.created_at.desc())).all()
    return templates.TemplateResponse(
        request=request, 
        name="projects.html", 
        context={
            "title": "Projects",
            "active_page": "projects",
            "projects": projects
        }
    )

@app.get("/videos", response_class=HTMLResponse)
async def list_videos(request: Request, db: Session = Depends(get_db)):
    videos = db.exec(select(VideoAsset).order_by(VideoAsset.created_at.desc())).all()
    return templates.TemplateResponse(
        request=request, 
        name="video_library.html", 
        context={
            "title": "Video Library",
            "active_page": "videos",
            "videos": videos
        }
    )

@app.get("/projects/{project_id}", response_class=HTMLResponse)
async def project_detail(project_id: int, request: Request, db: Session = Depends(get_db)):
    project = db.get(Project, project_id)
    if not project:
        return RedirectResponse(url="/projects")
    
    video_asset = db.get(VideoAsset, project.selected_video_asset_id) if project.selected_video_asset_id else None
    
    return templates.TemplateResponse(
        request=request, 
        name="project_detail.html", 
        context={
            "title": project.title,
            "active_page": "projects",
            "project": project,
            "video": video_asset
        }
    )

@app.post("/projects/{project_id}/generate")
async def trigger_generation(project_id: int, type: str = Form(...)):
    from .workers.tasks import generate_script_task, generate_voice_task, generate_subtitles_task, render_video_task
    
    if type == "script":
        generate_script_task.delay(project_id)
    elif type == "voice":
        generate_voice_task.delay(project_id)
    elif type == "subtitles":
        generate_subtitles_task.delay(project_id)
    elif type == "render":
        render_video_task.delay(project_id)
        
    return RedirectResponse(url=f"/projects/{project_id}", status_code=303)

@app.get("/jobs", response_class=HTMLResponse)
async def list_jobs(request: Request, db: Session = Depends(get_db)):
    render_jobs = db.exec(select(RenderJob).order_by(RenderJob.started_at.desc())).all()
    upload_jobs = db.exec(select(UploadJob).order_by(UploadJob.created_at.desc())).all()
    
    return templates.TemplateResponse(
        request=request, 
        name="jobs.html", 
        context={
            "title": "Job Queue",
            "active_page": "jobs",
            "renders": render_jobs,
            "uploads": upload_jobs
        }
    )

@app.post("/videos/upload")
async def upload_video_file(
    file: UploadFile = File(...), 
    category: str = Form("random"),
    db: Session = Depends(get_db)
):
    import uuid
    import os
    from .services.render_service import get_video_duration
    
    filename = f"{uuid.uuid4()}_{file.filename}"
    filepath = os.path.join(settings.VIDEOS_DIR, filename)
    
    with open(filepath, "wb") as f:
        f.write(await file.read())
    
    # Simple duration extraction
    try:
        duration = get_video_duration(filepath)
    except:
        duration = 0.0
        
    v = VideoAsset(title=file.filename, file_path=filepath, category=category, duration=duration)
    db.add(v)
    db.commit()
    return RedirectResponse(url="/videos", status_code=303)

@app.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    return templates.TemplateResponse(
        request=request, 
        name="base.html", 
        context={
            "title": "Settings",
            "active_page": "settings",
            "content_placeholder": "Settings implementation details go here."
        }
    )

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
