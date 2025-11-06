# 資産ティッカー説明辞書

各ティッカーが何を意味するかの詳細説明を含む辞書です。

## 使い方

### 基本的な使い方

```python
from app.utils.asset_descriptions import get_asset_description, get_all_descriptions

# 特定の資産の説明を取得
desc = get_asset_description("DXY")
print(desc["description"])  # "US Dollar Index (ドル指数) - 6つの主要通貨に対してドルの強さを測る指数"

# 全資産の説明を取得
all_descriptions = get_all_descriptions()
```

### DataService経由での使い方

```python
from app.services.data_service import DataService

data_service = DataService()

# 特定の資産の説明を取得
desc = data_service.get_asset_description("BTC")
print(desc["full_name_jp"])  # "ビットコイン"

# カテゴリ別に説明を取得
crypto_descriptions = data_service.get_descriptions_by_category("Crypto")
```

## データ構造

各資産の説明は以下の構造です：

```python
{
    "name": "DXY",                    # 資産名（内部コード）
    "ticker": "DX-Y.NYB",             # Yahoo Financeティッカー
    "category": "Currency",           # カテゴリ
    "description": "...",             # 簡潔な説明（日本語）
    "full_name_jp": "ドル指数",        # 日本語の正式名称
    "full_name_en": "US Dollar Index" # 英語の正式名称
}
```

## カテゴリ一覧

- **Currency**: 通貨（ドル指数、主要通貨ペア）
- **Commodity**: コモディティ（原油、金、銀、銅、ETF）
- **Japanese Stocks**: 日本株（日経平均、TOPIX、マザーズ、REIT）
- **US Stocks**: 米株（S&P500、NASDAQ、ダウ、ラッセル、セクターETF）
- **Bonds**: 債券（国債利回り、債券ETF）
- **Real Estate**: 不動産（リートETF）
- **Emerging Markets**: 新興国株（各国ETF）
- **Crypto**: クリプト（ビットコイン、イーサリアム）

## 全資産一覧

### 通貨 (5資産)
- DXY: ドル指数
- USD/JPY: 米ドル/日本円
- EUR/USD: ユーロ/米ドル
- GBP/USD: 英ポンド/米ドル
- AUD/USD: 豪ドル/米ドル

### コモディティ (9資産)
- WTI: WTI原油先物
- Brent: ブレント原油先物
- Gold: 金先物
- Silver: 銀先物
- Copper: 銅先物
- DBC: コモディティ指数ETF
- DBA: 農産物ETF
- LIT: リチウムETF
- URA: ウランETF

### 日本株 (4資産)
- Nikkei: 日経平均株価
- TOPIX: 東証株価指数
- Mothers: マザーズ指数（東証グロース）
- TSE_REIT: 東証REIT指数ETF

### 米株 (14資産)
- S&P500: S&P500指数
- NASDAQ100: NASDAQ100指数
- Dow: ダウ平均株価
- Russell2000: ラッセル2000指数
- XLK: テクノロジーセクターETF
- XLF: 金融セクターETF
- XLE: エネルギーセクターETF
- XLY: 一般消費財セクターETF
- XLV: ヘルスケアセクターETF
- XLI: 工業セクターETF
- XLB: 素材セクターETF
- XLRE: 不動産セクターETF
- XLC: 通信サービスセクターETF
- XLU: 公益事業セクターETF

### 債券 (9資産)
- US10Y: 米国10年国債利回り
- US02Y: 米国2年国債利回り
- JGB10Y: 日本10年国債利回り
- TLT: 米国長期国債ETF
- SHY: 米国短期国債ETF
- LQD: 投資適格社債ETF
- HYG: ハイイールド債ETF
- EMB: 新興国債券ETF
- TIP: インフレ連動債ETF

### 不動産 (1資産)
- VNQ: 米国リートETF

### 新興国株 (6資産)
- EEM: MSCI新興国ETF
- ASHR: 中国CSI300ETF
- INDY: インドNIFTY50ETF
- EWZ: ブラジル株ETF
- EWY: 韓国株ETF
- EWT: 台湾株ETF

### クリプト (2資産)
- BTC: ビットコイン
- ETH: イーサリアム

**合計: 50資産**

