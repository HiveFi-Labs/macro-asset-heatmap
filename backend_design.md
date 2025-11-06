# バックエンド設計書

## 1. アーキテクチャ概要

```
┌─────────────┐
│   Frontend  │ (React/Vue/Next.js)
└──────┬──────┘
       │ HTTP/REST API
       ▼
┌─────────────────────────────────────┐
│         FastAPI Backend             │
├─────────────────────────────────────┤
│  API Layer                          │
│  ├── /api/returns                   │
│  ├── /api/assets                    │
│  ├── /api/refresh                   │
│  └── /api/health                    │
├─────────────────────────────────────┤
│  Service Layer                      │
│  ├── DataService                    │
│  ├── ReturnCalculationService       │
│  └── CacheService                   │
├─────────────────────────────────────┤
│  Data Layer                         │
│  ├── SQLite (キャッシュ)              │
│  └── CSV (バックアップ)                │
└─────────────────────────────────────┘
       │
       ▼
┌─────────────────────────────────────┐
│   External APIs                     │
│  ├── Yahoo Finance (yfinance)       │
│  └── CoinGecko API                  │
└─────────────────────────────────────┘
```

## 2. プロジェクト構造

```
macro-asset-heatmap/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPIアプリケーションエントリーポイント
│   ├── config.py               # 設定管理
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py           # APIエンドポイント
│   ├── models/
│   │   ├── __init__.py
│   │   ├── schemas.py          # Pydanticスキーマ
│   │   └── database.py         # SQLiteモデル
│   ├── services/
│   │   ├── __init__.py
│   │   ├── data_service.py     # データ取得サービス
│   │   ├── return_service.py   # リターン計算サービス
│   │   └── cache_service.py    # キャッシュ管理サービス
│   └── utils/
│       ├── __init__.py
│       └── data_loader.py      # 既存のmacro_heatmap.pyの関数
├── static/                      # 静的ファイル（生成されたヒートマップ画像）
├── requirements.txt
├── .env                        # 環境変数
└── README.md
```

## 3. APIエンドポイント設計

### 3.1 GET /api/returns
リターンデータを取得

**レスポンス:**
```json
{
  "timestamp": "2025-11-02T12:00:00Z",
  "periods": ["Daily", "Weekly", "Monthly", "Yearly"],
  "data": {
    "DXY": {"Daily": 0.0, "Weekly": 1.04, "Monthly": 0.74, "Yearly": -6.47},
    "BTC": {"Daily": 0.40, "Weekly": -3.65, "Monthly": -0.76, "Yearly": 13.93},
    ...
  },
  "categories": {
    "Currency": ["DXY", "USD/JPY", ...],
    "Commodity": ["WTI", "Gold", ...],
    "Japanese Stocks": ["Nikkei", ...],
    "US Stocks": ["S&P500", ...],
    "Bonds": ["US10Y", "TLT", ...],
    "Crypto": ["BTC", "ETH"]
  }
}
```

### 3.2 GET /api/assets
資産一覧とメタデータを取得

**レスポンス:**
```json
{
  "assets": [
    {
      "name": "DXY",
      "ticker": "DX-Y.NYB",
      "category": "Currency",
      "description": "ドル指数"
    },
    ...
  ]
}
```

### 3.3 POST /api/refresh
データを強制的に更新（管理用）

**レスポンス:**
```json
{
  "status": "success",
  "message": "データ更新を開始しました",
  "estimated_time": "5-10分"
}
```

### 3.4 GET /api/health
ヘルスチェック

**レスポンス:**
```json
{
  "status": "healthy",
  "last_update": "2025-11-02T12:00:00Z",
  "data_age_minutes": 120
}
```

### 3.5 GET /api/heatmap/image
ヒートマップ画像を取得

**レスポンス:** PNG画像（バイナリ）

## 4. データモデル

### 4.1 SQLite スキーマ

```sql
-- リターンデータテーブル
CREATE TABLE returns_data (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    asset_name TEXT NOT NULL,
    daily_return REAL,
    weekly_return REAL,
    monthly_return REAL,
    yearly_return REAL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(asset_name)
);

-- 資産メタデータテーブル
CREATE TABLE assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    ticker TEXT NOT NULL,
    category TEXT NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT 1
);

-- キャッシュ管理テーブル
CREATE TABLE cache_metadata (
    key TEXT PRIMARY KEY,
    value TEXT,
    expires_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 4.2 Pydanticスキーマ

```python
class ReturnData(BaseModel):
    asset_name: str
    daily: float
    weekly: float
    monthly: float
    yearly: float

class ReturnsResponse(BaseModel):
    timestamp: datetime
    periods: List[str]
    data: Dict[str, Dict[str, float]]
    categories: Dict[str, List[str]]
```

## 5. サービス層設計

### 5.1 DataService
- `fetch_all_data()`: 全資産データを取得
- `fetch_asset(asset_name)`: 特定資産のデータ取得
- `get_asset_categories()`: カテゴリ別資産一覧取得

### 5.2 ReturnCalculationService
- `calculate_returns(price_data)`: リターン計算
- `format_for_api(returns_df)`: API用フォーマット変換

### 5.3 CacheService
- `get_cached_data(key)`: キャッシュ取得
- `set_cached_data(key, value, ttl)`: キャッシュ保存
- `invalidate_cache()`: キャッシュクリア
- `is_cache_valid(key)`: キャッシュ有効性チェック

## 6. キャッシュ戦略

- **データ取得**: 1時間ごとに更新（市場時間外は3時間）
- **リターン計算結果**: 30分間キャッシュ
- **ヒートマップ画像**: 1時間ごとに再生成
- **資産リスト**: 24時間キャッシュ（変更頻度低）

## 7. スケジューラー設計

### APScheduler設定
- **定期データ更新**: 毎時00分（市場時間外は3時間ごと）
- **ヒートマップ生成**: データ更新後自動実行

## 8. エラーハンドリング

- **外部API障害**: キャッシュデータを返す
- **データ取得失敗**: 部分的なデータでもレスポンス
- **計算エラー**: エラーメッセージと共に部分結果を返す

## 9. パフォーマンス最適化

- **非同期処理**: FastAPIの非同期機能を活用
- **並列データ取得**: 複数資産の同時取得
- **画像生成の最適化**: 事前生成 + キャッシュ
- **レスポンス圧縮**: gzip圧縮

## 10. セキュリティ

- **CORS設定**: 許可されたオリジンのみ
- **レート制限**: API呼び出し頻度制限
- **入力検証**: Pydanticによる自動バリデーション

