from sqlalchemy import Column, String, DateTime, Text, Integer, Boolean, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import uuid


class Image(Base):
    __tablename__ = "images"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    filename = Column(String, nullable=False)
    original_filename = Column(String)
    file_path = Column(String, nullable=False)
    thumbnail_path = Column(String)
    file_size = Column(Integer)
    mime_type = Column(String)
    width = Column(Integer)
    height = Column(Integer)

    # AI Generated
    clip_vector_id = Column(String)  # Qdrant point ID
    ocr_text = Column(Text)
    ai_tags = Column(Text)  # JSON string of tags
    ai_description = Column(Text)

    # Metadata
    source_type = Column(String)  # 'upload', 'folder', 'crawler'
    source_path = Column(String)  # Original path or URL
    folder_id = Column(String, nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    indexed_at = Column(DateTime(timezone=True))

    def __repr__(self):
        return f"<Image {self.filename}>"
