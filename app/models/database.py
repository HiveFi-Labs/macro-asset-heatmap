"""
データベースモデル（SQLite）
"""
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Boolean, TIMESTAMP, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from app.config import settings

# データベースエンジン
engine = create_engine(
    settings.DATABASE_URL.replace("sqlite:///", "sqlite:///"),
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ReturnsData(Base):
    """リターンデータテーブル"""
    __tablename__ = "returns_data"
    
    id = Column(Integer, primary_key=True, index=True)
    asset_name = Column(String, unique=True, index=True, nullable=False)
    daily_return = Column(Float)
    weekly_return = Column(Float)
    monthly_return = Column(Float)
    yearly_return = Column(Float)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AssetMetadata(Base):
    """資産メタデータテーブル"""
    __tablename__ = "assets"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    ticker = Column(String, nullable=False)
    category = Column(String, nullable=False)
    description = Column(Text)
    is_active = Column(Boolean, default=True)


class CacheMetadata(Base):
    """キャッシュ管理テーブル"""
    __tablename__ = "cache_metadata"
    
    key = Column(String, primary_key=True, index=True)
    value = Column(Text)
    expires_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    """データベース初期化"""
    settings.init_directories()
    Base.metadata.create_all(bind=engine)


def get_db():
    """データベースセッション取得"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

