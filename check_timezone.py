"""
Yahoo Financeから取得したデータのタイムゾーンを確認するスクリプト
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta, timezone
import pytz

# 様々な市場のティッカーをテスト
test_tickers = {
    "日本株": "^N225",  # 日経225
    "米国株": "^GSPC",  # S&P500
    "日本ETF": "1615.T",  # 日本銀行業ETF
    "米国ETF": "SPY",  # S&P500 ETF
    "通貨": "JPY=X",  # USD/JPY
    "商品": "GC=F",  # 金
    "債券": "^TNX",  # 米10年債
}

print("=" * 60)
print("Yahoo Financeデータのタイムゾーン確認")
print("=" * 60)

end_date = datetime.now(timezone.utc)
start_date = end_date - timedelta(days=30)

for name, ticker in test_tickers.items():
    try:
        ticker_obj = yf.Ticker(ticker)
        df = ticker_obj.history(start=start_date, end=end_date)
        
        if not df.empty:
            print(f"\n【{name}】ティッカー: {ticker}")
            print(f"  インデックスタイプ: {type(df.index)}")
            print(f"  タイムゾーン情報: {df.index.tz}")
            print(f"  最初の日付: {df.index[0]}")
            print(f"  最後の日付: {df.index[-1]}")
            print(f"  最初の日付（ISO形式）: {df.index[0].isoformat()}")
            print(f"  最後の日付（ISO形式）: {df.index[-1].isoformat()}")
            
            # タイムゾーンがある場合、UTCに変換
            if df.index.tz is not None:
                df_utc = df.copy()
                df_utc.index = df_utc.index.tz_convert('UTC')
                print(f"  UTC変換後（最初）: {df_utc.index[0]}")
                print(f"  UTC変換後（最後）: {df_utc.index[-1]}")
            
            # タイムゾーンを削除した場合
            df_naive = df.copy()
            if df_naive.index.tz is not None:
                df_naive.index = df_naive.index.tz_localize(None)
            print(f"  Naive datetime（最初）: {df_naive.index[0]}")
            print(f"  Naive datetime（最後）: {df_naive.index[-1]}")
            
            # 日次データに集約
            df_daily = df_naive.resample('D').last()
            print(f"  日次集約後（最初）: {df_daily.index[0]}")
            print(f"  日次集約後（最後）: {df_daily.index[-1]}")
            
        else:
            print(f"\n【{name}】ティッカー: {ticker} - データが取得できませんでした")
    except Exception as e:
        print(f"\n【{name}】ティッカー: {ticker} - エラー: {str(e)}")

print("\n" + "=" * 60)
print("現在のシステム時刻")
print("=" * 60)
print(f"UTC: {datetime.now(timezone.utc)}")
print(f"JST: {datetime.now(pytz.timezone('Asia/Tokyo'))}")
print(f"EST: {datetime.now(pytz.timezone('America/New_York'))}")
print(f"Naive (datetime.today()): {datetime.today()}")

