# マクロ資産ヒートマップ

マクロ資産間の相関・資金フローを視覚的に捉えるためのヒートマップツールです。

## 機能

- 複数カテゴリの資産データ取得（通貨、コモディティ、日本株、米株、クリプト、債券）
- 日次・週次・月次・年次のリターン計算
- ヒートマップ可視化

## インストール

```bash
pip install -r requirements.txt
```

## 使用方法

```bash
python macro_heatmap.py
```

実行すると：
1. Yahoo FinanceとCoinGeckoから過去5年間のデータを取得
2. 各種期間のリターンを計算
3. ヒートマップを生成・表示
4. 結果をCSVとPNG形式で保存

## 対象資産

- **通貨**: DXY
- **コモディティ**: WTI原油、金、銅、CRB指数
- **日本株**: 日経平均、TOPIX、マザーズ
- **米株**: S&P500、NASDAQ100、ダウ平均、VIX
- **クリプト**: BTC、ETH
- **債券**: 米10年国債利回り、米2年国債利回り、日本10年国債利回り、TLT

## 出力ファイル

### 基本出力（macro_heatmap.py実行時）

- `macro_returns_heatmap.png`: ヒートマップ画像
- `macro_returns.csv`: リターンデータ（CSV形式）

## 全PNG画像の生成

全てのPNG画像（14個）を生成するには、以下のコマンドを実行します：

```bash
python generate_all_pngs.py
```

このスクリプトは以下のPNG画像を生成します：

### Overview画像（`static/overview/`ディレクトリ）

1. **時系列ヒートマップ（4種類）**
   - `heatmap_timeseries_daily.png` - 日次リターンの時系列ヒートマップ
   - `heatmap_timeseries_weekly.png` - 週次リターンの時系列ヒートマップ
   - `heatmap_timeseries_monthly.png` - 月次リターンの時系列ヒートマップ
   - `heatmap_timeseries_yearly.png` - 年次リターンの時系列ヒートマップ

2. **相関ヒートマップ**
   - `correlation_heatmap.png` - 資産間の相関行列ヒートマップ

3. **折れ線グラフ（2種類）**
   - `linechart_daily.png` - 日次累積リターンの折れ線グラフ
   - `linechart_daily_pca_denoised.png` - PCA第1主成分除去後の累積リターン折れ線グラフ

### Detail画像（`static/detail/`ディレクトリ）

1. **時系列ヒートマップ（4種類）**
   - `heatmap_timeseries_daily.png` - 日次リターンの時系列ヒートマップ
   - `heatmap_timeseries_weekly.png` - 週次リターンの時系列ヒートマップ
   - `heatmap_timeseries_monthly.png` - 月次リターンの時系列ヒートマップ
   - `heatmap_timeseries_yearly.png` - 年次リターンの時系列ヒートマップ

2. **相関ヒートマップ**
   - `correlation_heatmap.png` - 資産間の相関行列ヒートマップ

3. **折れ線グラフ（2種類）**
   - `linechart_daily.png` - 日次累積リターンの折れ線グラフ
   - `linechart_daily_pca_denoised.png` - PCA第1主成分除去後の累積リターン折れ線グラフ

### 出力例

#### Overview画像の例

**時系列ヒートマップ（日次）**
![Overview 時系列ヒートマップ（日次）](static/overview/heatmap_timeseries_daily.png)

**相関ヒートマップ**
![Overview 相関ヒートマップ](static/overview/correlation_heatmap.png)

**日次折れ線グラフ**
![Overview 日次折れ線グラフ](static/overview/linechart_daily.png)

**PCA除去折れ線グラフ**
![Overview PCA除去折れ線グラフ](static/overview/linechart_daily_pca_denoised.png)

#### Detail画像の例

**時系列ヒートマップ（日次）**
![Detail 時系列ヒートマップ（日次）](static/detail/heatmap_timeseries_daily.png)

**相関ヒートマップ**
![Detail 相関ヒートマップ](static/detail/correlation_heatmap.png)

**日次折れ線グラフ**
![Detail 日次折れ線グラフ](static/detail/linechart_daily.png)

**PCA除去折れ線グラフ**
![Detail PCA除去折れ線グラフ](static/detail/linechart_daily_pca_denoised.png)

### 個別生成

特定の種類のPNGのみを生成したい場合は、以下のスクリプトを使用できます：

- **時系列ヒートマップのみ**: `python regenerate_heatmaps.py`
- **相関ヒートマップのみ**: `python test_correlation.py`
- **PCA除去折れ線グラフのみ**: `python test_pca_denoised.py`

