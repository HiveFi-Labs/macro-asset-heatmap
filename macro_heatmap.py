"""
マクロ資産間の相関・資金フローを視覚的に捉えるヒートマップツール
"""

import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from pycoingecko import CoinGeckoAPI
import seaborn as sns
import matplotlib.pyplot as plt
import warnings

warnings.filterwarnings('ignore')

# CoinGecko API初期化
cg = CoinGeckoAPI()


def is_jpy_denominated(ticker):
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


def get_yahoo_data(assets, start_date, end_date):
    """
    Yahoo Financeからデータを取得し、JPY建ての資産をUSD建てに変換
    
    Args:
        assets: dict {表示名: ティッカー}
        start_date: datetime
        end_date: datetime
    
    Returns:
        DataFrame: 調整後終値のデータ（全資産USD建て）
    """
    print("Yahoo Financeからデータを取得中...")
    
    # 欠損値を処理できるように個別に取得
    data_dict = {}
    jpy_assets = {}  # JPY建ての資産を記録
    
    # USD/JPYのレートを取得（JPY建て資産の変換に使用）
    usd_jpy_ticker = "JPY=X"
    usd_jpy_rate = None
    
    for name, ticker in assets.items():
        try:
            print(f"  {name} ({ticker}) を取得中...", end=" ")
            ticker_obj = yf.Ticker(ticker)
            df = ticker_obj.history(start=start_date, end=end_date)
            
            if not df.empty and 'Close' in df.columns:
                # Adj Closeがあればそれを使用、なければCloseを使用
                price_col = 'Adj Close' if 'Adj Close' in df.columns else 'Close'
                price_data = df[price_col]
                
                # USD/JPYのレートを取得（JPY建て資産の変換に必要）
                if ticker == usd_jpy_ticker:
                    usd_jpy_rate = price_data
                
                # JPY建てかどうかを記録
                if is_jpy_denominated(ticker):
                    jpy_assets[name] = price_data
                else:
                    data_dict[name] = price_data
                print("✓")
            else:
                print(f"✗ (データなし)")
        except Exception as e:
            print(f"✗ ({str(e)[:50]})")
    
    # USD/JPYのレートが取得できなかった場合、再度取得を試みる
    if usd_jpy_rate is None and jpy_assets:
        try:
            usd_jpy_obj = yf.Ticker(usd_jpy_ticker)
            usd_jpy_df = usd_jpy_obj.history(start=start_date, end=end_date)
            if not usd_jpy_df.empty and 'Close' in usd_jpy_df.columns:
                price_col = 'Adj Close' if 'Adj Close' in usd_jpy_df.columns else 'Close'
                usd_jpy_rate = usd_jpy_df[price_col]
        except Exception:
            pass
    
    # JPY建ての資産をUSD建てに変換
    if usd_jpy_rate is not None and jpy_assets:
        print("  JPY建て資産をUSD建てに変換中...")
        for name, jpy_price in jpy_assets.items():
            # USD/JPYのレートで割ることでUSD建てに変換
            # 日付でアライメントしてから変換
            aligned_usd_jpy = usd_jpy_rate.reindex(jpy_price.index, method='ffill').bfill()
            usd_price = jpy_price / aligned_usd_jpy
            data_dict[name] = usd_price
            print(f"    {name}: JPY建て → USD建てに変換 ✓")
    elif jpy_assets:
        # USD/JPYのレートが取得できない場合、警告を出すがデータはそのまま追加
        print("  警告: USD/JPYのレートが取得できませんでした。JPY建てのままです。")
        for name, jpy_price in jpy_assets.items():
            data_dict[name] = jpy_price
    
    # DataFrameに結合
    if data_dict:
        data = pd.DataFrame(data_dict)
        data.index = pd.to_datetime(data.index)
        # タイムゾーンを削除（naiveに統一）
        if data.index.tz is not None:
            data.index = data.index.tz_localize(None)
        # NaNを前方補完してから後方補完
        data = data.ffill().bfill()
        return data
    else:
        return pd.DataFrame()


def get_crypto_data(start_date, end_date):
    """
    CoinGeckoからクリプトデータを取得
    
    Args:
        start_date: datetime
        end_date: datetime
    
    Returns:
        DataFrame: BTC, ETH, Total Market Cap, BTC Dominance
    """
    print("\nCoinGeckoからクリプトデータを取得中...")
    
    # UNIXタイムスタンプに変換
    start_ts = int(start_date.timestamp())
    end_ts = int(end_date.timestamp())
    
    crypto_data = {}
    
    try:
        # BTC
        print("  BTCを取得中...")
        btc = cg.get_coin_market_chart_range_by_id(
            'bitcoin', 'usd', start_ts, end_ts
        )
        if 'prices' in btc:
            btc_df = pd.DataFrame(btc['prices'], columns=['timestamp', 'BTC'])
            btc_df['timestamp'] = pd.to_datetime(btc_df['timestamp'], unit='ms')
            btc_df.set_index('timestamp', inplace=True)
            crypto_data['BTC'] = btc_df['BTC']
        
        # ETH
        print("  ETHを取得中...")
        eth = cg.get_coin_market_chart_range_by_id(
            'ethereum', 'usd', start_ts, end_ts
        )
        if 'prices' in eth:
            eth_df = pd.DataFrame(eth['prices'], columns=['timestamp', 'ETH'])
            eth_df['timestamp'] = pd.to_datetime(eth_df['timestamp'], unit='ms')
            eth_df.set_index('timestamp', inplace=True)
            crypto_data['ETH'] = eth_df['ETH']
        
        # Total Market Cap (global)
        print("  Total Market Capを取得中...")
        global_data = cg.get_global()
        if 'data' in global_data and 'total_market_cap' in global_data['data']:
            # 過去データは個別に取得が必要な場合があるため、
            # 最新値のみ取得（履歴取得は別APIが必要）
            print("    注意: Total Market Capは最新値のみ取得可能です")
        
        # BTC Dominance
        print("  BTC Dominanceを取得中...")
        btc_dom = cg.get_global()
        if 'data' in btc_dom and 'market_cap_percentage' in btc_dom['data']:
            btc_dom_value = btc_dom['data']['market_cap_percentage'].get('btc', None)
            if btc_dom_value:
                print(f"    現在のBTC Dominance: {btc_dom_value:.2f}%")
                # 履歴取得は複雑なため、ここでは最新値のみ
        
    except Exception as e:
        print(f"    エラー: {str(e)}")
    
    if crypto_data:
        crypto_df = pd.DataFrame(crypto_data)
        if not isinstance(crypto_df.index, pd.DatetimeIndex):
            crypto_df.index = pd.to_datetime(crypto_df.index)
        # タイムゾーンを削除（naiveに統一）
        if crypto_df.index.tz is not None:
            crypto_df.index = crypto_df.index.tz_localize(None)
        # 日次データにリサンプル（最後の値）
        crypto_df = crypto_df.resample('D').last().ffill()
        return crypto_df
    else:
        return pd.DataFrame()


def calculate_returns(data, periods={'Daily': 1, 'Weekly': 5, 'Monthly': 21, 'Yearly': 252}):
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


def create_heatmap(returns_df, title="Asset Returns Heatmap (%)", save_path=None):
    """
    ヒートマップを作成
    
    Args:
        returns_df: DataFrame (リターンデータ)
        title: str (タイトル)
        save_path: str (保存パス、Noneの場合は表示のみ)
    """
    plt.figure(figsize=(12, max(8, len(returns_df) * 0.4)))
    
    # RdYlGnカラーマップ（赤-黄-緑）
    sns.heatmap(
        returns_df,
        annot=True,
        cmap="RdYlGn",
        center=0,
        fmt=".2f",
        cbar_kws={"label": "Return (%)"},
        linewidths=0.5,
        linecolor='gray'
    )
    
    plt.title(title, fontsize=16, fontweight='bold', pad=20)
    plt.xlabel("Period", fontsize=12)
    plt.ylabel("Asset", fontsize=12)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\nヒートマップを保存しました: {save_path}")
    
    plt.show()


def main():
    """メイン関数"""
    # 期間設定（CoinGecko無料版は365日まで）
    end_date = datetime.today()
    start_date = end_date - timedelta(days=365)
    
    print(f"データ取得期間: {start_date.date()} ～ {end_date.date()}\n")
    
    # Yahoo Financeの資産定義
    yahoo_assets = {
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
        "Nikkei": "^N225",
        "TOPIX": "^TOPX",
        "Mothers": "^MOTHERS",
        "TSE_REIT": "1343.T",  # 東証REIT指数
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
    
    # Yahoo Financeデータ取得
    yahoo_data = get_yahoo_data(yahoo_assets, start_date, end_date)
    
    # CoinGeckoからクリプトデータ取得（バックアップ、必要に応じて）
    # crypto_data = get_crypto_data(start_date, end_date)
    crypto_data = pd.DataFrame()  # Yahoo Financeから取得するため無効化
    
    # データを結合
    dataframes = []
    if not yahoo_data.empty:
        dataframes.append(yahoo_data)
    if not crypto_data.empty:
        dataframes.append(crypto_data)
    
    if not dataframes:
        print("\nエラー: データが取得できませんでした。")
        return
    
    # タイムゾーンを統一してから結合
    for i, df in enumerate(dataframes):
        if isinstance(df.index, pd.DatetimeIndex) and df.index.tz is not None:
            dataframes[i] = df.copy()
            dataframes[i].index = dataframes[i].index.tz_localize(None)
    
    all_data = pd.concat(dataframes, axis=1)
    
    # 日次データに統一（最後の値で補完）
    if not isinstance(all_data.index, pd.DatetimeIndex):
        all_data.index = pd.to_datetime(all_data.index)
    
    # タイムゾーンがないことを確認
    if all_data.index.tz is not None:
        all_data.index = all_data.index.tz_localize(None)
    
    all_data = all_data.resample('D').last().ffill().bfill()
    
    # データが十分あるかチェック
    if all_data.empty or len(all_data) < 10:
        print("\nエラー: 十分なデータが取得できませんでした。")
        return
    
    print(f"\n取得したデータ: {len(all_data)} 日分")
    print(f"対象資産数: {len(all_data.columns)}")
    print(f"資産リスト: {', '.join(all_data.columns)}")
    
    # リターン計算
    print("\nリターンを計算中...")
    returns = calculate_returns(all_data)
    
    if returns.empty:
        print("\nエラー: リターンを計算できませんでした。")
        return
    
    print("\n=== リターン一覧 ===")
    print(returns)
    
    # ヒートマップ作成
    print("\nヒートマップを作成中...")
    create_heatmap(returns, save_path="macro_returns_heatmap.png")
    
    # CSV保存
    returns.to_csv("macro_returns.csv")
    print("リターンデータをCSVに保存しました: macro_returns.csv")


if __name__ == "__main__":
    main()

