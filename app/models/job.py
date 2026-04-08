from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field

class RenderJob(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    status: str = "queued"  # queued, processing, completed, failed
    progress: int = 0
    output_path: Optional[str] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    error_message: Optional[str] = None

class UploadJob(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    project_id: int = Field(foreign_key="project.id")
    platform: str = "YouTube"
    status: str = "queued"  # queued, processing, completed, failed
    uploaded_url: Optional[str] = None
    error_message: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
