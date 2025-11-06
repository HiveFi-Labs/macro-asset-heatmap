"""
キャッシュ管理サービス
"""
from datetime import datetime, timedelta
from typing import Any, Optional
import json
import pickle
from sqlalchemy.orm import Session
from app.models.database import CacheMetadata
from app.config import settings


class CacheService:
    """キャッシュ管理サービス"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_cached_data(self, key: str) -> Optional[Any]:
        """
        キャッシュデータを取得
        
        Args:
            key: キャッシュキー
        
        Returns:
            キャッシュデータ（存在しない場合はNone）
        """
        cache = self.db.query(CacheMetadata).filter(
            CacheMetadata.key == key
        ).first()
        
        if cache is None:
            return None
        
        # 有効期限チェック
        if cache.expires_at and cache.expires_at < datetime.utcnow():
            self.db.delete(cache)
            self.db.commit()
            return None
        
        # データをデシリアライズ
        try:
            return pickle.loads(cache.value.encode('latin1'))
        except Exception:
            try:
                return json.loads(cache.value)
            except Exception:
                return cache.value
    
    def set_cached_data(
        self,
        key: str,
        value: Any,
        ttl_seconds: Optional[int] = None
    ):
        """
        キャッシュデータを保存
        
        Args:
            key: キャッシュキー
            value: キャッシュ値
            ttl_seconds: 有効期限（秒）、Noneの場合はデフォルト値を使用
        """
        # データをシリアライズ
        try:
            serialized_value = pickle.dumps(value).decode('latin1')
        except Exception:
            try:
                serialized_value = json.dumps(value)
            except Exception:
                serialized_value = str(value)
        
        # 有効期限を計算
        if ttl_seconds is None:
            ttl_seconds = settings.CACHE_TTL_RETURNS
        
        expires_at = datetime.utcnow() + timedelta(seconds=ttl_seconds)
        
        # 既存のキャッシュを確認
        cache = self.db.query(CacheMetadata).filter(
            CacheMetadata.key == key
        ).first()
        
        if cache:
            cache.value = serialized_value
            cache.expires_at = expires_at
        else:
            cache = CacheMetadata(
                key=key,
                value=serialized_value,
                expires_at=expires_at
            )
            self.db.add(cache)
        
        self.db.commit()
    
    def invalidate_cache(self, key: Optional[str] = None):
        """
        キャッシュを無効化
        
        Args:
            key: キャッシュキー（Noneの場合は全キャッシュを削除）
        """
        if key:
            cache = self.db.query(CacheMetadata).filter(
                CacheMetadata.key == key
            ).first()
            if cache:
                self.db.delete(cache)
        else:
            self.db.query(CacheMetadata).delete()
        
        self.db.commit()
    
    def is_cache_valid(self, key: str) -> bool:
        """
        キャッシュが有効かチェック
        
        Args:
            key: キャッシュキー
        
        Returns:
            有効な場合はTrue
        """
        cache = self.db.query(CacheMetadata).filter(
            CacheMetadata.key == key
        ).first()
        
        if cache is None:
            return False
        
        if cache.expires_at and cache.expires_at < datetime.utcnow():
            return False
        
        return True

