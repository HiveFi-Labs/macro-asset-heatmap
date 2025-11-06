# バックエンド API ドキュメント

## 概要

マクロ資産ヒートマップのバックエンドAPIです。FastAPIベースのRESTful APIを提供します。

## セットアップ

### 1. 依存関係のインストール

```bash
pip install -r requirements.txt
```

### 2. データベース初期化

データベースは自動的に初期化されます（初回起動時）。

### 3. サーバー起動

```bash
# 開発モード
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# 本番モード
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 4. API ドキュメント確認

ブラウザで以下のURLにアクセス:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## APIエンドポイント

### GET /api/returns
リターンデータを取得

**レスポンス例:**
```json
{
  "timestamp": "2025-11-02T12:00:00Z",
  "periods": ["Daily", "Weekly", "Monthly", "Yearly"],
  "data": {
    "DXY": {
      "Daily": 0.0,
      "Weekly": 1.04,
      "Monthly": 0.74,
      "Yearly": -6.47
    },
    ...
  },
  "categories": {
    "Currency": ["DXY", "USD/JPY", ...],
    "Commodity": ["WTI", "Gold", ...],
    ...
  }
}
```

### GET /api/assets
資産一覧を取得

**レスポンス例:**
```json
{
  "assets": [
    {
      "name": "DXY",
      "ticker": "DX-Y.NYB",
      "category": "Currency",
      "description": null,
      "is_active": true
    },
    ...
  ],
  "total": 50
}
```

### POST /api/refresh
データを強制的に更新（管理用）

### GET /api/health
ヘルスチェック

**レスポンス例:**
```json
{
  "status": "healthy",
  "last_update": "2025-11-02T12:00:00Z",
  "data_age_minutes": 120,
  "version": "1.0.0"
}
```

### GET /api/heatmap/image
ヒートマップ画像を取得（PNG形式）

## プロジェクト構造

```
app/
├── main.py              # FastAPIアプリケーションエントリーポイント
├── config.py            # 設定管理
├── api/
│   └── routes.py        # APIエンドポイント
├── models/
│   ├── schemas.py       # Pydanticスキーマ
│   └── database.py      # SQLiteモデル
├── services/
│   ├── data_service.py      # データ取得サービス
│   ├── return_service.py    # リターン計算サービス
│   ├── cache_service.py     # キャッシュ管理サービス
│   └── scheduler.py         # スケジューラー
└── utils/
    └── data_loader.py   # データ取得ユーティリティ
```

## キャッシュ戦略

- **リターンデータ**: 30分間キャッシュ
- **ヒートマップ画像**: 1時間間キャッシュ
- **資産リスト**: 24時間キャッシュ

## スケジューラー

- **定期データ更新**: 毎時00分に自動実行
- **データ取得期間**: 過去365日（CoinGecko制限）

## データベース

SQLiteを使用（`data/heatmap.db`）

### テーブル構造

- `returns_data`: リターンデータ
- `assets`: 資産メタデータ
- `cache_metadata`: キャッシュ管理

## 環境変数

`.env`ファイル（オプション）:

```
DEBUG=False
DATABASE_URL=sqlite:///./data/heatmap.db
```

## トラブルシューティング

### データ取得エラー
- Yahoo Financeのレート制限に注意
- 一部のティッカーは取得できない可能性があります

### データベースエラー
- `data/`ディレクトリの書き込み権限を確認
- データベースファイルを削除して再初期化可能

## 今後の拡張予定

- [ ] ヒートマップ画像の自動生成機能
- [ ] 相関行列の計算・可視化
- [ ] 時系列チャートAPI
- [ ] WebSocketによるリアルタイム更新
- [ ] 認証機能（JWT）

