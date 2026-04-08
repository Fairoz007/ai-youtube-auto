from typing import Optional
from datetime import datetime
from sqlmodel import SQLModel, Field

class Project(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    story_type: str  # Horror, Mystery, Thriller, Sad Story, Confession, Motivational
    duration: int  # 30, 45, 60, 90
    script: Optional[str] = None
    selected_voice: str = "Male Deep"
    subtitle_style: str = "TikTok Bold"
    title_overlay: bool = True
    background_music: bool = True
    auto_upload: bool = False
    
    status: str = "draft"  # draft, script_generated, voice_generated, subtitle_generated, rendering, completed, failed
    
    selected_video_asset_id: Optional[int] = Field(default=None, foreign_key="videoasset.id")
    audio_asset_id: Optional[int] = Field(default=None, foreign_key="audioasset.id")
    subtitle_asset_id: Optional[int] = Field(default=None, foreign_key="subtitleasset.id")
    
    output_path: Optional[str] = None
    
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
