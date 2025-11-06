"""
設定管理
"""
import os
from pathlib import Path
from typing import List

BASE_DIR = Path(__file__).parent.parent


class Settings:
    """アプリケーション設定"""
    
    # アプリケーション設定
    APP_NAME: str = "Macro Asset Heatmap API"
    VERSION: str = "1.0.0"
    DEBUG: bool = os.getenv("DEBUG", "False").lower() == "true"
    
    # API設定
    API_PREFIX: str = "/api"
    CORS_ORIGINS: List[str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]
    
    # データベース設定
    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'data' / 'heatmap.db'}"
    DATABASE_PATH: Path = BASE_DIR / "data" / "heatmap.db"
    
    # データ取得設定
    DATA_LOOKBACK_DAYS: int = 1825  # 5年間のデータ（約1825日）
    DATA_UPDATE_INTERVAL_HOURS: int = 1  # データ更新間隔（時間）
    
    # 期間別データ取得設定
    PERIOD_LOOKBACK_DAYS: dict = {
        'Daily': 30,      # 直近1ヶ月
        'Weekly': 365,    # 直近1年
        'Monthly': 1095,  # 直近3年（約1095日）
        'Yearly': 1825    # 直近5年（デフォルト）
    }
    
    # ヒートマップ表示順序（detailディレクトリ用）
    DETAIL_PERIOD_DISPLAY_ORDER: List[str] = ['Daily', 'Weekly', 'Monthly', 'Yearly']
    
    # ヒートマップ表示順序（overviewディレクトリ用）
    OVERVIEW_PERIOD_DISPLAY_ORDER: List[str] = ['Daily', 'Weekly', 'Monthly', 'Yearly']
    
    # キャッシュ設定
    CACHE_TTL_RETURNS: int = 1800  # リターンデータ（30分）
    CACHE_TTL_HEATMAP: int = 3600  # ヒートマップ画像（1時間）
    CACHE_TTL_ASSETS: int = 86400  # 資産リスト（24時間）
    
    # ファイルパス
    STATIC_DIR: Path = BASE_DIR / "static"
    DATA_DIR: Path = BASE_DIR / "data"
    
    # 資産カテゴリ定義
    ASSET_CATEGORIES = {
        "Currency": ["DXY", "USD/JPY", "EUR/USD", "GBP/USD", "AUD/USD"],
        "Commodity": ["WTI", "Brent", "Gold", "Silver", "Copper", "DBC", "DBA", "LIT", "URA"],
        "Japanese Stocks": ["Nikkei225", "TOPIX", "Mothers", "TSE_REIT"] + 
                     ["JP_Banks", "JP_Securities", "JP_RealEstate", "JP_Construction",
                      "JP_Steel", "JP_NonFerrous", "JP_SteelNonFerrous", "JP_Machinery", "JP_Auto", "JP_Electrical",
                      "JP_Chemicals", "JP_Pharma", "JP_Food", "JP_Retail", "JP_Services",
                      "JP_IT", "JP_Mining", "JP_Materials"],
        "US Stocks": ["S&P500", "NASDAQ100", "Dow", "Russell2000"] + 
                     ["XLK", "XLF", "XLE", "XLY", "XLV", "XLI", "XLB", "XLRE", "XLC", "XLU"],
        "Bonds": ["US10Y", "US02Y", "JGB10Y", "TLT", "SHY", "LQD", "HYG", "EMB", "TIP"],
        "Real Estate": ["VNQ", "TSE_REIT"],
        "Emerging Markets": ["EEM", "ASHR", "INDY", "EWZ", "EWY", "EWT"],
        "Crypto": ["BTC", "ETH"],
    }
    
    @classmethod
    def init_directories(cls):
        """必要なディレクトリを作成"""
        cls.DATA_DIR.mkdir(exist_ok=True)
        cls.STATIC_DIR.mkdir(exist_ok=True)


settings = Settings()

