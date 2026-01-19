from datetime import datetime
from enum import Enum
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Dict, Any, List
from backend.database import db

class JobStatus(str, Enum):
    CREATED = "created"
    QUEUED = "queued"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"

class Job(db.Model):
    __tablename__ = 'jobs'

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    user_id: Mapped[str] = mapped_column(sa.ForeignKey('users.id'), nullable=False)
    
    filename: Mapped[str] = mapped_column(sa.String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(default=datetime.utcnow, onupdate=datetime.utcnow)
    
    status: Mapped[JobStatus] = mapped_column(sa.Enum(JobStatus), default=JobStatus.CREATED)
    environment: Mapped[str] = mapped_column(default="cloud") # 'cloud' or 'local'
    
    # Progress Tracking
    total_records: Mapped[int] = mapped_column(default=0)
    processed_count: Mapped[int] = mapped_column(default=0)
    success_count: Mapped[int] = mapped_column(default=0)
    failure_count: Mapped[int] = mapped_column(default=0)
    
    # Metadata
    metadata_json: Mapped[Dict[str, Any]] = mapped_column(sa.JSON, default={})
    
    # Relationships
    user = relationship("User", back_populates="jobs")
    audit_logs = relationship("AuditLog", back_populates="job", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "filename": self.filename,
            "status": self.status.value,
            "environment": self.environment,
            "progress": {
                "total": self.total_records,
                "processed": self.processed_count,
                "success": self.success_count,
                "failed": self.failure_count
            },
            "created_at": self.created_at.isoformat()
        }

class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    
    id: Mapped[int] = mapped_column(primary_key=True)
    job_id: Mapped[str] = mapped_column(sa.ForeignKey('jobs.id'))
    timestamp: Mapped[datetime] = mapped_column(default=datetime.utcnow)
    level: Mapped[str] = mapped_column(default='INFO')
    message: Mapped[str] = mapped_column(sa.Text)
    
    job = relationship("Job", back_populates="audit_logs")
