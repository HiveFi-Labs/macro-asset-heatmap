# 時系列ヒートマップ生成機能

## 概要

ヒストリカルデータから各時点でのリターンを計算し、時系列のヒートマップを生成します。Daily、Weekly、Monthly、Yearlyの各期間ごとにPNG画像が生成されます。

## 機能

### 1. 時系列リターン計算

各資産について、各時点でのリターンを計算：
- **Daily**: 1日前からのリターン
- **Weekly**: 5日前からのリターン
- **Monthly**: 21日前からのリターン
- **Yearly**: 252日前からのリターン

### 2. ヒートマップ生成

各期間について、以下の形式でヒートマップを生成：
- **X軸**: 資産名
- **Y軸**: 日付（時系列）
- **色**: リターン（%）
  - 緑: プラスリターン
  - 赤: マイナスリターン

### 3. 自動生成

- **1時間ごとのデータ更新時に自動生成**
- **起動時の初期データ読み込み時に生成**
- **手動で生成可能**

## APIエンドポイント

### GET /api/heatmap/image/{heatmap_type}/{period}

特定期間のヒートマップ画像を取得

**パラメータ:**
- `heatmap_type`: ヒートマップタイプ（overview または detail）
- `period`: 期間名（daily, weekly, monthly, yearly）
- `regenerate`: 強制的に再生成するか（デフォルト: false）

**例:**
```bash
# Overview - Daily期間のヒートマップを取得
GET /api/heatmap/image/overview/daily

# Detail - Weekly期間のヒートマップを強制再生成して取得
GET /api/heatmap/image/detail/weekly?regenerate=true
```

**レスポンス:**
- PNG画像（バイナリ）

### POST /api/heatmap/generate

全期間のヒートマップを生成

**パラメータ:**
- `heatmap_type`: ヒートマップタイプ（"overview", "detail", "both"）（デフォルト: "both"）

**レスポンス:**
```json
{
  "status": "success",
  "message": "ヒートマップ生成を開始しました (type: both)",
  "heatmap_type": "both",
  "periods": ["Daily", "Weekly", "Monthly", "Yearly"]
}
```

## 生成されるファイル

`static/` ディレクトリ配下に以下のファイルが生成されます：

### Overview（概要版）
`static/overview/` ディレクトリに以下が生成されます：
- `heatmap_timeseries_daily.png` - 日次リターンの時系列ヒートマップ
- `heatmap_timeseries_weekly.png` - 週次リターンの時系列ヒートマップ
- `heatmap_timeseries_monthly.png` - 月次リターンの時系列ヒートマップ
- `heatmap_timeseries_yearly.png` - 年次リターンの時系列ヒートマップ

### Detail（詳細版）
`static/detail/` ディレクトリに以下が生成されます：
- `heatmap_timeseries_daily.png` - 日次リターンの時系列ヒートマップ
- `heatmap_timeseries_weekly.png` - 週次リターンの時系列ヒートマップ
- `heatmap_timeseries_monthly.png` - 月次リターンの時系列ヒートマップ
- `heatmap_timeseries_yearly.png` - 年次リターンの時系列ヒートマップ

## サンプリング設定

データが多い場合、表示を軽くするためにサンプリングされます：

- **Daily**: 全データ（サンプリングなし）
- **Weekly**: 全データ（サンプリングなし）
- **Monthly**: 7日ごと
- **Yearly**: 30日ごと

## 使用例

### Pythonから直接生成

```python
from app.services.heatmap_service import HeatmapService

heatmap_service = HeatmapService()

# 特定期間のヒートマップを生成（overview）
daily_path = heatmap_service.generate_period_heatmap("Daily", output_subdir="overview")

# 特定期間のヒートマップを生成（detail）
daily_path = heatmap_service.generate_period_heatmap("Daily", output_subdir="detail")

# Overviewヒートマップを全期間生成
overview_files = heatmap_service.generate_overview_heatmaps()

# Detailヒートマップを全期間生成
detail_files = heatmap_service.generate_detail_heatmaps()
```

### cURLから生成

```bash
# Overview - Daily期間のヒートマップを取得
curl -O http://localhost:8000/api/heatmap/image/overview/daily

# Detail - Weekly期間のヒートマップを取得
curl -O http://localhost:8000/api/heatmap/image/detail/weekly

# 全期間のヒートマップを生成（overview と detail の両方）
curl -X POST http://localhost:8000/api/heatmap/generate

# Overviewのみ生成
curl -X POST "http://localhost:8000/api/heatmap/generate?heatmap_type=overview"
```

## パフォーマンス

- **データ取得**: 約1-2分（70資産の場合）
- **リターン計算**: 約10-30秒
- **ヒートマップ生成**: 約5-10秒/期間（全期間で約20-40秒）

**合計**: 約2-3分（全期間生成の場合）

## 注意事項

1. **データ量**: 過去365日分のデータを使用
2. **メモリ使用量**: 資産数×日数に比例して増加
3. **生成時間**: 資産数が多いほど時間がかかります
4. **自動生成**: 1時間ごとのデータ更新時に自動生成されます

## 今後の拡張予定

- [ ] カスタム期間の指定
- [ ] アニメーションGIF生成
- [ ] インタラクティブなヒートマップ（Plotly）
- [ ] 相関行列の時系列可視化

