# 重複資産調査レポート

## 調査日
2024年

## 概要
同じティッカーシンボルを使用しているが、異なる名前で定義されている資産を調査しました。

## 重複しているティッカー

### 1. `^DJI` (ダウ平均株価)
- **資産名**: `Dow`, `Dow_Weekend`
- **定義ファイル**: `app/utils/asset_groups.py`
- **状態**: 両方とも同じティッカー`^DJI`を使用。コメントに「代替：実際のティッカーを確認が必要（一時的に同じ）」と記載。
- **違い**: 実装上の違いなし。`Dow_Weekend`は「週末」用のデータを想定している可能性があるが、現時点では同じデータを参照。

### 2. `^N225` (日経平均株価)
- **資産名**: `Nikkei`, `Nikkei225`, `Nikkei_AfterHours`
- **定義ファイル**: 
  - `app/utils/asset_groups.py` (Nikkei225, Nikkei_AfterHours)
  - `app/utils/data_loader.py` (Nikkei)
- **状態**: 全て同じティッカー`^N225`を使用。`Nikkei_AfterHours`にはコメント「代替：実際のティッカーを確認が必要（一時的に同じ）」と記載。
- **違い**: 
  - `Nikkei`: 日経平均株価
  - `Nikkei225`: 日経平均株価（同じ）
  - `Nikkei_AfterHours`: 日経平均株価（後場）を想定しているが、実装上の違いなし

### 3. `GC=F` (金先物)
- **資産名**: `Gold`, `Gold_JPY`
- **定義ファイル**: 
  - `app/utils/asset_groups.py` (両方)
  - `app/utils/data_loader.py` (Gold)
  - `COMMODITY_DETAIL` (Gold)
- **状態**: 両方とも同じティッカー`GC=F`を使用。`Gold_JPY`にはコメント「代替：実際のティッカーを確認が必要（一時的に同じ）」と記載。
- **違い**: 
  - `Gold`: 金先物（USD建て）
  - `Gold_JPY`: 金先物（円建て）を想定しているが、実装上の違いなし。USD建てへの変換処理は別途実装されている可能性

### 4. `CL=F` (WTI原油先物)
- **資産名**: `WTI`, `WTI_Crude`
- **定義ファイル**: 
  - `app/utils/asset_groups.py` (WTI_Crude)
  - `app/utils/data_loader.py` (WTI)
  - `COMMODITY_DETAIL` (WTI)
- **状態**: 両方とも同じティッカー`CL=F`を使用。
- **違い**: 実装上の違いなし。名前の違いのみ。

### 5. `JPY=X` (米ドル/日本円)
- **資産名**: `USD/JPY`, `USDJPY`
- **定義ファイル**: 
  - `app/utils/asset_groups.py` (USDJPY)
  - `app/utils/data_loader.py` (USD/JPY)
  - `CURRENCY_DETAIL` (USD/JPY)
- **状態**: 両方とも同じティッカー`JPY=X`を使用。
- **違い**: 実装上の違いなし。名前の表記の違いのみ（スラッシュあり/なし）。

### 6. `^GSPC` (S&P500指数)
- **資産名**: `S&P500`, `SP500`
- **定義ファイル**: 
  - `app/utils/asset_groups.py` (SP500)
  - `US_SECTORS` (S&P500)
- **状態**: 両方とも同じティッカー`^GSPC`を使用。
- **違い**: 実装上の違いなし。名前の表記の違いのみ（アンパサンドあり/なし）。

### 7. `1628.T` (日本株ETF)
- **資産名**: `JP_Insurance`, `JP_Shipping`
- **定義ファイル**: `app/utils/asset_groups.py`
- **状態**: 両方とも同じティッカー`1628.T`を使用。
- **違い**: 
  - `JP_Insurance`: 保険業ETF
  - `JP_Shipping`: 海運業ETF
  - **注意**: CSVファイルの説明にも「注意：保険業ETFとティッカーが重複する可能性あり」と記載あり
  - **問題**: 実際に異なるETFを指している可能性が高い。実際のティッカーを確認する必要あり。

### 8. `1619.T` (日本株ETF)
- **資産名**: `JP_Utilities`, `JP_Mining`
- **定義ファイル**: `app/utils/asset_groups.py`
- **状態**: 両方とも同じティッカー`1619.T`を使用。
- **違い**: 
  - `JP_Utilities`: 電力・ガスETF
  - `JP_Mining`: 鉱業ETF
  - **注意**: CSVファイルの説明にも「注意：電力・ガスETFとティッカーが重複する可能性あり」と記載あり
  - **問題**: 実際に異なるETFを指している可能性が高い。実際のティッカーを確認する必要あり。

## 問題の分類

### 問題レベル: 高
以下の資産は、実際に異なるETFを指している可能性が高く、即座に確認が必要です：

1. **`JP_Insurance` vs `JP_Shipping`** (1628.T)
   - 保険業ETFと海運業ETFは異なるETFである可能性が高い

2. **`JP_Utilities` vs `JP_Mining`** (1619.T)
   - 電力・ガスETFと鉱業ETFは異なるETFである可能性が高い

### 問題レベル: 中
以下の資産は、将来的に異なる実装を想定しているが、現時点では同じデータを参照：

1. **`Dow` vs `Dow_Weekend`** (^DJI)
   - 週末データのフィルタリングが必要な可能性

2. **`Nikkei_AfterHours`** (^N225)
   - 後場データのフィルタリングが必要な可能性

3. **`Gold_JPY`** (GC=F)
   - 円建てデータへの変換が必要な可能性

### 問題レベル: 低
以下の資産は、単なる名前の表記の違いのみで、実装上の問題はなし：

1. **`USD/JPY` vs `USDJPY`** (JPY=X)
   - スラッシュあり/なしの違いのみ

2. **`S&P500` vs `SP500`** (^GSPC)
   - アンパサンドあり/なしの違いのみ

3. **`WTI` vs `WTI_Crude`** (CL=F)
   - 名前の違いのみ

4. **`Nikkei` vs `Nikkei225`** (^N225)
   - 名前の違いのみ

## 推奨アクション

### 即座に対応が必要
1. **JP_InsuranceとJP_Shippingのティッカー確認**
   - 実際のETFティッカーを確認し、正しいティッカーに修正
   - または、重複している場合は一方を削除

2. **JP_UtilitiesとJP_Miningのティッカー確認**
   - 実際のETFティッカーを確認し、正しいティッカーに修正
   - または、重複している場合は一方を削除

### 将来的に対応が必要
1. **Dow_Weekendの実装**
   - 週末データのみをフィルタリングする処理を追加
   - または、不要な場合は削除

2. **Nikkei_AfterHoursの実装**
   - 後場データのみをフィルタリングする処理を追加
   - または、不要な場合は削除

3. **Gold_JPYの実装**
   - 円建てデータへの変換処理を追加
   - または、不要な場合は削除

### 整理が必要
1. **名前の統一**
   - `USD/JPY`と`USDJPY`のどちらかに統一
   - `S&P500`と`SP500`のどちらかに統一
   - `WTI`と`WTI_Crude`のどちらかに統一
   - `Nikkei`と`Nikkei225`のどちらかに統一

## 備考
- コメントに「代替：実際のティッカーを確認が必要（一時的に同じ）」と記載されている資産は、将来的に修正が必要な可能性があります
- CSVファイル（`asset_descriptions.csv`）にも重複に関する注意書きが記載されています

## 更新履歴
- 2024年: 主要な資産名に統一
  - `USDJPY` → `USD/JPY` (スラッシュありが標準)
  - `SP500` → `S&P500` (アンパサンドありが標準)
  - `WTI_Crude` → `WTI` (短縮形が標準)
  - `Nikkei` → `Nikkei225` (asset_groups.pyとdata_loader.pyで統一)
  - `Growth250` → `Mothers` (正式名称に統一)
  - `UST10Y` → `US10Y` (短縮形が標準)
  - 意図的な重複も削除して統一
    - `Dow_Weekend` を削除（`Dow`に統一）
    - `Gold_JPY` を削除（`Gold`に統一）
    - `Nikkei_AfterHours` を削除（`Nikkei225`に統一）

## 現在の状態
- OVERVIEW_ASSETS内の重複: **全て解消**
- 残っている重複（確認が必要）:
  - `JP_Insurance` / `JP_Shipping` (1628.T) - 実際に異なるETFの可能性
  - `JP_Utilities` / `JP_Mining` (1619.T) - 実際に異なるETFの可能性

