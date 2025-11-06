# タイムゾーン処理の設計方針

## 問題の現状

現在のコードでは、以下のタイムゾーン関連の問題が発生している可能性があります：

1. **`datetime.today()`の使用**: ローカル時間を使用しているが、Yahoo Financeから取得したデータのタイムゾーンが異なる可能性がある
2. **タイムゾーンの削除**: `tz_localize(None)`でタイムゾーンを削除しているが、元のタイムゾーンを考慮せずに削除しているため、日付がずれる可能性がある
3. **市場別のタイムゾーン**: 異なる市場のデータが異なるタイムゾーンで返される可能性がある
   - 日本市場（日本株、日本債券）: JST (UTC+9)
   - 米国市場（米株、米債券）: EST/EDT (UTC-5/-4) または UTC
   - 商品市場（金、原油など）: 複数のタイムゾーン
   - 通貨市場: 24時間取引だが、データはUTCまたは取引所時間
4. **日次データの集約**: `resample('D')`はタイムゾーンに依存するため、タイムゾーンが適切でないと日付がずれる可能性がある

## 解決策の検討

### 方針1: UTCに統一（推奨）

**メリット:**
- 国際的な標準タイムゾーン
- 複数の市場のデータを扱う場合に適している
- システム間の互換性が高い

**デメリット:**
- 日本時間ベースの表示が必要な場合、変換が必要

**実装方法:**
1. Yahoo Financeから取得したデータをUTCに変換
2. すべての日付計算をUTCで行う
3. 表示時に必要に応じてJSTに変換

### 方針2: JST（日本時間）に統一

**メリット:**
- 日本での使用に適している
- 表示が直感的

**デメリット:**
- 米国市場のデータが1日ずれる可能性がある（日本時間で見ると前日となる）
- 国際的な標準ではない

### 方針3: 市場ごとに適切なタイムゾーンを保持

**メリット:**
- 各市場の実際の取引時間に基づいた正確な日付

**デメリット:**
- 実装が複雑
- データ結合時にタイムゾーンの変換が必要
- 日次データの集約が複雑になる

## 推奨される解決策

**方針1（UTCに統一）を推奨**します。理由：

1. **国際的な標準**: 複数市場のデータを扱う場合、UTCが最も適切
2. **一貫性**: すべてのデータを同じ基準で扱える
3. **拡張性**: 将来的に他の市場を追加する場合も対応しやすい

## 実装方針

### 1. データ取得時のタイムゾーン処理（重要）

**確認結果**: Yahoo Financeは市場ごとに異なるタイムゾーンでデータを返します：
- 日本市場（日本株、日本ETF）: `Asia/Tokyo` (JST, UTC+9)
- 米国市場（米国株、米国ETF、商品）: `America/New_York` (EST/EDT, UTC-5/-4)
- 通貨ペア: `Europe/London` (BST/GMT, UTC+0/+1)
- 債券: `America/Chicago` (CST/CDT, UTC-6/-5)

**現在の問題**: タイムゾーンを削除（`tz_localize(None)`）する際、元のタイムゾーンを考慮せずに削除しているため、日付がずれる可能性があります。

**解決策**: すべてのデータをUTCに変換してから、タイムゾーンを削除します：

```python
# Yahoo Financeから取得したデータをUTCに変換
if data.index.tz is not None:
    # タイムゾーンが設定されている場合はUTCに変換
    data.index = data.index.tz_convert('UTC')
else:
    # タイムゾーンがない場合は、市場に応じてタイムゾーンを設定してからUTCに変換
    # （通常はYahoo Financeのデータはタイムゾーン情報を持つ）
    # 日本市場のデータ: JSTと仮定
    # 米国市場のデータ: EST/EDTと仮定
    # ただし、実際にはYahoo Financeのデータは通常タイムゾーン情報を持つ
    pass

# UTCに変換した後、タイムゾーンを削除（naive datetimeに統一）
# ただし、UTC基準の日付として扱う
data.index = data.index.tz_localize(None)
```

**注意**: タイムゾーンを削除する前にUTCに変換することが重要です。そうしないと、日付が1日ずれる可能性があります。

### 2. 日付計算の統一

```python
from datetime import datetime, timezone

# datetime.today()の代わりにUTCを使用
end_date = datetime.now(timezone.utc).date()  # または datetime.utcnow().date()
start_date = end_date - timedelta(days=lookback_days)
```

### 3. 日次データの集約

```python
# UTC基準で日次データに集約
# resample('D')はUTC基準で実行される
data = data.resample('D', label='left', closed='left').last()
```

### 4. 表示時のタイムゾーン変換

```python
# ヒートマップの日付ラベルを生成する際、必要に応じてJSTに変換
# ただし、データ自体はUTC基準で保持
if period_name == 'Daily':
    # UTC基準の日付をそのまま使用、またはJSTに変換
    heatmap_data.columns = heatmap_data.columns.strftime('%Y-%m-%d')
```

## 実装の詳細

### ステップ1: タイムゾーン変換ユーティリティの作成

`app/utils/timezone_utils.py`を作成し、タイムゾーン変換の共通処理を実装

### ステップ2: データローダーの修正

`app/utils/data_loader.py`の`get_yahoo_data`関数を修正し、UTC基準でデータを処理

### ステップ3: 日付計算の統一

`datetime.today()`を`datetime.now(timezone.utc)`または`datetime.utcnow()`に置き換え

### ステップ4: テストと検証

実際のデータでタイムゾーンのずれが解消されているか確認

## 注意事項

1. **Yahoo Financeのデータのタイムゾーン**: 確認済み。市場ごとに異なるタイムゾーンで返されます：
   - 日本市場: `Asia/Tokyo`
   - 米国市場: `America/New_York`
   - 通貨ペア: `Europe/London`
   - 債券: `America/Chicago`
2. **市場の取引時間**: 各市場の取引時間を考慮して、日次データの集約方法を決定
3. **サマータイム**: 米国市場のサマータイム（DST）は自動的に処理されます（pytz/zoneinfoが対応）
4. **UTC変換のタイミング**: タイムゾーンを削除する前にUTCに変換することが重要。そうしないと、日付が1日ずれる可能性があります

## 具体的な実装例

### 修正前（現在のコード）

```python
# タイムゾーンを削除（naiveに統一）
if data.index.tz is not None:
    data.index = data.index.tz_localize(None)  # 問題: UTCに変換せずに削除
```

### 修正後（推奨）

```python
# タイムゾーンをUTCに変換してから削除
if data.index.tz is not None:
    data.index = data.index.tz_convert('UTC')  # まずUTCに変換
data.index = data.index.tz_localize(None)  # その後、タイムゾーン情報を削除
```

### 日付計算の修正

```python
# 修正前
end_date = datetime.today()  # ローカル時間

# 修正後
from datetime import datetime, timezone
end_date = datetime.now(timezone.utc).date()  # UTC基準
# または
end_date = datetime.utcnow().date()  # UTC基準（非推奨、utcnowは非推奨）
```

## 次のステップ

1. ✅ Yahoo Finance APIの実際のデータでタイムゾーンを確認（完了）
2. 上記の方針に基づいて実装
3. テストと検証

## 実装の優先順位

1. **最優先**: `app/utils/data_loader.py`の`get_yahoo_data`関数を修正
   - タイムゾーンをUTCに変換してから削除
2. **重要**: `app/services/heatmap_service.py`の`fetch_asset_group_data`関数を修正
   - 同様にUTC変換を追加
3. **重要**: `datetime.today()`を`datetime.now(timezone.utc).date()`に置き換え
   - `app/utils/data_loader.py`の`fetch_all_asset_data`関数
   - `app/services/heatmap_service.py`の`fetch_asset_group_data`関数
4. **推奨**: タイムゾーン変換のユーティリティ関数を作成
   - `app/utils/timezone_utils.py`を作成し、共通処理を実装

