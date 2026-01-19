from datetime import datetime
from typing import List
from backend.database import db
import sqlalchemy as sa
from sqlalchemy.orm import Mapped, mapped_column, relationship

class User(db.Model):
    __tablename__ = 'users'

    id: Mapped[str] = mapped_column(sa.String(36), primary_key=True)
    username: Mapped[str] = mapped_column(sa.String(64), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(sa.String(120), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(sa.String(128))
    
    # Quotas & Limits
    message_quota: Mapped[int] = mapped_column(default=100)
    messages_sent_this_month: Mapped[int] = mapped_column(default=0)
    
    # Role: 'admin', 'user'
    role: Mapped[str] = mapped_column(default='user')
    
    # Relations
    jobs = relationship("Job", back_populates="user")
    
    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "quota": {
                "limit": self.message_quota,
                "used": self.messages_sent_this_month,
                "remaining": self.message_quota - self.messages_sent_this_month
            }
        }
