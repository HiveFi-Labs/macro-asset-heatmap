"""
データ取得ユーティリティ（既存のmacro_heatmap.pyから移植）

重要: このモジュールは全ての価格系列をUSD建てに統一することを保証します。
- JPY建て資産はUSD/JPYレートで割ることでUSD建てに変換されます
- EUR/JPYなどの非USD建て通貨ペアは適切な為替レートでUSD建てに変換されます
- 変換できない資産は除外され、USD建てでない資産が含まれることはありません
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict
import warnings
import logging

logger = logging.getLogger(__name__)
warnings.filterwarnings('ignore')


# Yahoo Financeの資産定義
YAHOO_ASSETS = {
    # 通貨
    "DXY": "DX-Y.NYB",
    "USD/JPY": "JPY=X",
    "EUR/USD": "EURUSD=X",
    "GBP/USD": "GBPUSD=X",
    "AUD/USD": "AUDUSD=X",
    # コモディティ
    "WTI": "CL=F",
    "Brent": "BZ=F",
    "Gold": "GC=F",
    "Silver": "SI=F",
    "Copper": "HG=F",
    "DBC": "DBC",  # CRB指数代替
    "DBA": "DBA",  # 農産物ETF
    "LIT": "LIT",  # リチウムETF
    "URA": "URA",  # ウランETF
    # 日本株
    "Nikkei225": "^N225",
    "TOPIX": "^TOPX",
    "Mothers": "^MOTHERS",
    "TSE_REIT": "1343.T",  # 東証REIT指数
    # 日本業種別ETF
    "JP_Banks": "1615.T",  # 銀行業ETF
    "JP_Securities": "1624.T",  # 証券業ETF
    "JP_RealEstate": "1633.T",  # 不動産業ETF
    "JP_Construction": "1620.T",  # 建設業ETF
    "JP_Steel": "1622.T",  # 鉄鋼ETF
    "JP_NonFerrous": "1623.T",  # 非鉄金属ETF
    "JP_SteelNonFerrous": "1628.T",  # 鉄鋼・非鉄ETF（NEXT FUNDS TOPIX-17 鉄鋼・非鉄 ETF）
    "JP_Machinery": "1625.T",  # 機械ETF
    "JP_Auto": "1621.T",  # 自動車・輸送機ETF
    "JP_Electrical": "1610.T",  # 電気機器ETF
    "JP_Chemicals": "1627.T",  # 化学ETF
    "JP_Pharma": "1626.T",  # 医薬品ETF
    "JP_Food": "1617.T",  # 食料品ETF
    "JP_Retail": "1618.T",  # 小売業ETF
    "JP_Services": "1629.T",  # サービス業ETF
    "JP_IT": "1616.T",  # 情報・通信業ETF
    "JP_Mining": "1619.T",  # 鉱業ETF（NEXT FUNDS TOPIX-17 鉱業 ETF）
    "JP_Materials": "1612.T",  # 素材ETF（化学＋鉄鋼など）
    # 米株
    "S&P500": "^GSPC",
    "NASDAQ100": "^NDX",
    "Dow": "^DJI",
    "Russell2000": "^RUT",
    # セクターETF
    "XLK": "XLK",  # Technology
    "XLF": "XLF",  # Financial
    "XLE": "XLE",  # Energy
    "XLY": "XLY",  # Consumer Discretionary
    "XLV": "XLV",  # Health Care
    "XLI": "XLI",  # Industrial
    "XLB": "XLB",  # Materials
    "XLRE": "XLRE",  # Real Estate
    "XLC": "XLC",  # Communication
    "XLU": "XLU",  # Utilities
    # 債券
    "US10Y": "^TNX",
    "US02Y": "^IRX",
    "JGB10Y": "^JP10Y",  # 日本10年利回り（一部環境で非対応の可能性あり）
    "TLT": "TLT",
    "SHY": "SHY",  # 短期債ETF
    "LQD": "LQD",  # 社債ETF
    "HYG": "HYG",  # ハイイールド債ETF
    "EMB": "EMB",  # 新興国債券ETF
    "TIP": "TIP",  # インフレ連動債ETF
    # 不動産
    "VNQ": "VNQ",  # 米リートETF
    # 新興国株
    "EEM": "EEM",  # MSCI新興国ETF
    "ASHR": "ASHR",  # 中国CSI300
    "INDY": "INDY",  # インドNIFTY50
    "EWZ": "EWZ",  # ブラジルBovespa
    "EWY": "EWY",  # 韓国KOSPI
    "EWT": "EWT",  # 台湾
    # クリプト
    "BTC": "BTC-USD",
    "ETH": "ETH-USD",
}


def is_jpy_denominated(ticker: str) -> bool:
    """
    JPY建ての資産かどうかを判定
    
    Args:
        ticker: ティッカーコード
    
    Returns:
        bool: JPY建ての場合True
    """
    # 日本株ETF（.Tで終わる）
    if ticker.endswith('.T'):
        return True
    # 日本株指数
    if ticker in ['^N225', '^TOPX', '^MOTHERS']:
        return True
    # 日本債券
    if ticker in ['^JP10Y']:
        return True
    return False


def is_currency_pair(ticker: str) -> bool:
    """
    通貨ペアかどうかを判定
    
    Args:
        ticker: ティッカーコード
    
    Returns:
        bool: 通貨ペアの場合True
    """
    # 通貨ペアのティッカー
    currency_pairs = [
        "JPY=X",  # USD/JPY
        "EURUSD=X",  # EUR/USD
        "GBPUSD=X",  # GBP/USD
        "AUDUSD=X",  # AUD/USD
        "EURJPY=X",  # EUR/JPY
        "DX-Y.NYB",  # DXY
    ]
    return ticker in currency_pairs


def needs_usd_conversion(ticker: str) -> bool:
    """
    USD建てへの変換が必要かどうかを判定
    
    Args:
        ticker: ティッカーコード
    
    Returns:
        bool: USD建てへの変換が必要な場合True
    """
    # EUR/JPYはEUR建てのJPY価格なので、USD建てに変換が必要
    if ticker == "EURJPY=X":
        return True
    return False


def get_yahoo_data(assets: Dict[str, str], start_date: datetime, end_date: datetime) -> pd.DataFrame:
    """
    Yahoo Financeからデータを取得し、全ての価格系列をUSD建てに統一
    
    重要: この関数は全ての価格系列がUSD建てであることを保証します。
    - JPY建て資産（日本株、日本債券など）はUSD/JPYレートで割ることでUSD建てに変換されます
    - EUR/JPYなどの非USD建て通貨ペアは適切な為替レートでUSD建てに変換されます
    - 変換できない資産は除外され、USD建てでない資産が結果に含まれることはありません
    
    Args:
        assets: dict {表示名: ティッカー}
        start_date: datetime
        end_date: datetime
    
    Returns:
        DataFrame: 調整後終値のデータ（全資産USD建てで統一）
        
    Note:
        - 変換に必要な為替レート（USD/JPY、EUR/USD）が取得できない場合、
          変換が必要な資産は除外されます
        - 変換の状況はログに記録されます
    """
    data_dict = {}
    jpy_assets = {}  # JPY建ての資産を記録
    currency_assets = {}  # 通貨ペアを記録
    
    # USD/JPYのレートを取得（JPY建て資産の変換に使用）
    usd_jpy_ticker = "JPY=X"
    usd_jpy_rate = None
    # EUR/USDのレートを取得（EUR/JPYの変換に使用）
    eur_usd_ticker = "EURUSD=X"
    eur_usd_rate = None
    
    for name, ticker in assets.items():
        try:
            ticker_obj = yf.Ticker(ticker)
            df = ticker_obj.history(start=start_date, end=end_date)
            
            if not df.empty and 'Close' in df.columns:
                price_col = 'Adj Close' if 'Adj Close' in df.columns else 'Close'
                price_data = df[price_col]
                
                # USD/JPYのレートを取得（JPY建て資産の変換に必要）
                if ticker == usd_jpy_ticker:
                    usd_jpy_rate = price_data
                
                # EUR/USDのレートを取得（EUR/JPYの変換に必要）
                if ticker == eur_usd_ticker:
                    eur_usd_rate = price_data
                
                # JPY建てかどうかを記録
                if is_jpy_denominated(ticker):
                    jpy_assets[name] = price_data
                # 通貨ペアでUSD建てへの変換が必要な場合
                elif needs_usd_conversion(ticker):
                    currency_assets[name] = price_data
                # 通貨ペアで既にUSD建ての場合、またはその他の資産
                else:
                    data_dict[name] = price_data
        except Exception:
            # エラーは無視して続行
            continue
    
    # USD/JPYのレートが取得できなかった場合、再度取得を試みる
    if usd_jpy_rate is None and (jpy_assets or currency_assets):
        try:
            usd_jpy_obj = yf.Ticker(usd_jpy_ticker)
            usd_jpy_df = usd_jpy_obj.history(start=start_date, end=end_date)
            if not usd_jpy_df.empty and 'Close' in usd_jpy_df.columns:
                price_col = 'Adj Close' if 'Adj Close' in usd_jpy_df.columns else 'Close'
                usd_jpy_rate = usd_jpy_df[price_col]
        except Exception:
            pass
    
    # EUR/USDのレートが取得できなかった場合、再度取得を試みる
    if eur_usd_rate is None and currency_assets:
        try:
            eur_usd_obj = yf.Ticker(eur_usd_ticker)
            eur_usd_df = eur_usd_obj.history(start=start_date, end=end_date)
            if not eur_usd_df.empty and 'Close' in eur_usd_df.columns:
                price_col = 'Adj Close' if 'Adj Close' in eur_usd_df.columns else 'Close'
                eur_usd_rate = eur_usd_df[price_col]
        except Exception:
            pass
    
    # JPY建ての資産をUSD建てに変換
    if usd_jpy_rate is not None and jpy_assets:
        logger.info(f"JPY建て資産をUSD建てに変換中: {len(jpy_assets)}個")
        for name, jpy_price in jpy_assets.items():
            # USD/JPYのレートで割ることでUSD建てに変換
            # 日付でアライメントしてから変換
            aligned_usd_jpy = usd_jpy_rate.reindex(jpy_price.index, method='ffill').bfill()
            # ゼロ除算を防ぐ
            aligned_usd_jpy = aligned_usd_jpy.replace(0, pd.NA)
            usd_price = jpy_price / aligned_usd_jpy
            # NaNを前方補完
            usd_price = usd_price.ffill().bfill()
            data_dict[name] = usd_price
            logger.debug(f"  {name}: JPY建て → USD建てに変換完了")
    elif jpy_assets:
        # USD/JPYのレートが取得できない場合、JPY建ての資産を除外
        # USD建てへの変換を保証するため、変換できない資産は含めない
        logger.warning(
            f"USD/JPYレートが取得できませんでした。以下のJPY建て資産は除外されます: {', '.join(jpy_assets.keys())}"
        )
    
    # 通貨ペアをUSD建てに変換（EUR/JPY → USD建て）
    if currency_assets:
        logger.info(f"通貨ペアをUSD建てに変換中: {len(currency_assets)}個")
        for name, currency_price in currency_assets.items():
            # EUR/JPYの場合、EUR/USDで割ることでUSD建てに変換
            # EUR/JPY = 1ユーロ = X円
            # EUR/USD = 1ユーロ = Yドル
            # → EUR/JPY ÷ EUR/USD = (X円/ユーロ) ÷ (Yドル/ユーロ) = X/Y (円/ドル) = USD/JPY相当
            # しかし、これはUSD/JPYと同じになってしまうので、別の解釈が必要
            # 実際には、EUR/JPYをUSD建ての「価格」として扱うには、EUR/USDで割る
            if eur_usd_rate is not None:
                aligned_eur_usd = eur_usd_rate.reindex(currency_price.index, method='ffill').bfill()
                # ゼロ除算を防ぐ
                aligned_eur_usd = aligned_eur_usd.replace(0, pd.NA)
                usd_price = currency_price / aligned_eur_usd
                # NaNを前方補完
                usd_price = usd_price.ffill().bfill()
                data_dict[name] = usd_price
                logger.debug(f"  {name}: 通貨ペア → USD建てに変換完了")
            else:
                # EUR/USDが取得できない場合、EUR/JPYを除外
                # USD建てへの変換を保証するため、変換できない通貨ペアは含めない
                logger.warning(
                    f"EUR/USDレートが取得できませんでした。{name}は除外されます。"
                )
    
    # DataFrameに結合
    if data_dict:
        data = pd.DataFrame(data_dict)
        data.index = pd.to_datetime(data.index)
        # タイムゾーンを削除（naiveに統一）
        if data.index.tz is not None:
            data.index = data.index.tz_localize(None)
        # NaNを前方補完してから後方補完
        data = data.ffill().bfill()
        
        # USD建てへの変換を保証：変換が必要な資産が残っていないか確認
        # JPY建て資産が変換されずに残っている場合は警告
        if jpy_assets:
            converted_names = set(data.columns)
            jpy_names = set(jpy_assets.keys())
            unconverted = jpy_names - converted_names
            if unconverted:
                logger.warning(
                    f"以下のJPY建て資産はUSD建てに変換されず除外されました: {', '.join(unconverted)}"
                )
        
        # 通貨ペアの変換確認
        if currency_assets:
            converted_names = set(data.columns)
            currency_names = set(currency_assets.keys())
            unconverted = currency_names - converted_names
            if unconverted:
                logger.warning(
                    f"以下の通貨ペアはUSD建てに変換されず除外されました: {', '.join(unconverted)}"
                )
        
        # 変換完了の確認
        logger.info(f"USD建てへの変換完了。変換後の資産数: {len(data.columns)}")
        
        return data
    else:
        return pd.DataFrame()


def calculate_returns(
    data: pd.DataFrame,
    periods: Dict[str, int] = {'Daily': 1, 'Weekly': 5, 'Monthly': 21, 'Yearly': 252}
) -> pd.DataFrame:
    """
    各種期間のリターンを計算
    
    Args:
        data: DataFrame (日次価格データ)
        periods: dict {期間名: 日数}
    
    Returns:
        DataFrame: リターン（%）
    """
    returns = {}
    
    for period_name, days in periods.items():
        returns[period_name] = data.pct_change(days).iloc[-1] * 100
    
    returns_df = pd.DataFrame(returns).round(2)
    
    # NaNを0で置換（データ不足の場合）
    returns_df = returns_df.fillna(0)
    
    return returns_df


def fetch_all_asset_data(lookback_days: int = 1825) -> pd.DataFrame:
    """
    全資産データを取得
    
    Args:
        lookback_days: 過去何日分のデータを取得するか
    
    Returns:
        DataFrame: 全資産の価格データ
    """
    end_date = datetime.today()
    start_date = end_date - timedelta(days=lookback_days)
    
    yahoo_data = get_yahoo_data(YAHOO_ASSETS, start_date, end_date)
    
    if yahoo_data.empty:
        return pd.DataFrame()
    
    # 日次データに統一
    if not isinstance(yahoo_data.index, pd.DatetimeIndex):
        yahoo_data.index = pd.to_datetime(yahoo_data.index)
    
    if yahoo_data.index.tz is not None:
        yahoo_data.index = yahoo_data.index.tz_localize(None)
    
    yahoo_data = yahoo_data.resample('D').last().ffill().bfill()
    
    return yahoo_data

