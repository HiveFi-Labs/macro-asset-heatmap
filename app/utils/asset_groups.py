"""
資産グループ定義（粒度大と詳細）
"""

# 粒度大のヒートマップ用資産定義
OVERVIEW_ASSETS = {
    # 日本
    "Nikkei225": "^N225",
    "TOPIX": "^TOPX",
    "Mothers": "^MOTHERS",  # マザーズ指数
    "Nikkei_VI": "^VIXJ",  # 日本VIX（取得できない場合はスキップ）
    
    # 米国
    "Dow": "^DJI",
    "NASDAQ": "^IXIC",
    "S&P500": "^GSPC",
    "SOX": "^SOX",
    "VIX": "^VIX",
    
    # 国債
    "JGB10Y": "^JP10Y",  # またはJP10Y:IND（取得できない場合はスキップ）
    "US10Y": "^TNX",
    
    # 為替（ドル建てに統一）
    "USD/JPY": "JPY=X",
    "EURJPY": "EURJPY=X",
    
    # コモディティ
    "Gold": "GC=F",  # 金先物
    "WTI": "CL=F",  # WTI原油
    
    # クリプト（USD建て）
    "BTC": "BTC-USD",
    "ETH": "ETH-USD",
}

# 詳細ヒートマップ用資産定義（日本株セクター・産業）
JAPANESE_SECTORS = {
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
    "JP_Materials": "1612.T",  # 素材ETF
    "TSE_REIT": "1343.T",  # 東証REIT指数
}

# 詳細ヒートマップ用資産定義（米株セクター）
US_SECTORS = {
    # 米株セクターETF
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
    "S&P500": "^GSPC",
    "NASDAQ100": "^NDX",
    "Russell2000": "^RUT",
}

# 詳細ヒートマップ用資産定義（コモディティ詳細）
COMMODITY_DETAIL = {
    "WTI": "CL=F",
    "Brent": "BZ=F",
    "Gold": "GC=F",
    "Silver": "SI=F",
    "Copper": "HG=F",
    "DBC": "DBC",  # コモディティ指数ETF
    "DBA": "DBA",  # 農産物ETF
    "LIT": "LIT",  # リチウムETF
    "URA": "URA",  # ウランETF
}

# 詳細ヒートマップ用資産定義（新興国）
EMERGING_MARKETS = {
    "EEM": "EEM",  # MSCI新興国ETF
    "ASHR": "ASHR",  # 中国CSI300
    "INDY": "INDY",  # インドNIFTY50
    "EWZ": "EWZ",  # ブラジルBovespa
    "EWY": "EWY",  # 韓国KOSPI
    "EWT": "EWT",  # 台湾
}

# 詳細ヒートマップ用資産定義（債券詳細）
BONDS_DETAIL = {
    "US10Y": "^TNX",
    "US02Y": "^IRX",
    "TLT": "TLT",
    "SHY": "SHY",  # 短期債ETF
    "LQD": "LQD",  # 社債ETF
    "HYG": "HYG",  # ハイイールド債ETF
    "EMB": "EMB",  # 新興国債券ETF
    "TIP": "TIP",  # インフレ連動債ETF
}

# 詳細ヒートマップ用資産定義（通貨詳細）
# 全てドル建てに統一
CURRENCY_DETAIL = {
    "DXY": "DX-Y.NYB",  # ドル指数（為替レートの一種）
    "USD/JPY": "JPY=X",  # 既にドル建て（1ドル = X円）
    "EUR/USD": "EURUSD=X",  # 既にドル建て（1ユーロ = Xドル）
    "GBP/USD": "GBPUSD=X",  # 既にドル建て（1ポンド = Xドル）
    "AUD/USD": "AUDUSD=X",  # 既にドル建て（1豪ドル = Xドル）
}

# 詳細ヒートマップ用資産定義（不動産）
REAL_ESTATE_DETAIL = {
    "VNQ": "VNQ",  # 米リートETF
    "TSE_REIT": "1343.T",  # 東証REIT指数
}

# 全詳細ヒートマップ用資産（結合）
DETAIL_ASSETS = {
    **JAPANESE_SECTORS,
    **US_SECTORS,
    **COMMODITY_DETAIL,
    **EMERGING_MARKETS,
    **BONDS_DETAIL,
    **CURRENCY_DETAIL,
    **REAL_ESTATE_DETAIL,
}

# カテゴリ定義（粒度大）
OVERVIEW_CATEGORIES = {
    "Japan": ["Nikkei225", "TOPIX", "Mothers", "Nikkei_VI"],
    "US": ["Dow", "NASDAQ", "S&P500", "SOX", "VIX"],
    "Bonds": ["JGB10Y", "US10Y"],
    "FX": ["USD/JPY", "EURJPY"],  # 為替レート（ドル建てに統一）
    "Commodity": ["Gold", "WTI"],
    "Crypto": ["BTC", "ETH"],
}

# カテゴリ定義（詳細）
DETAIL_CATEGORIES = {
    "Japanese_Sectors": list(JAPANESE_SECTORS.keys()),
    "US_Sectors": list(US_SECTORS.keys()),
    "Commodity_Detail": list(COMMODITY_DETAIL.keys()),
    "Emerging_Markets": list(EMERGING_MARKETS.keys()),
    "Bonds_Detail": list(BONDS_DETAIL.keys()),
    "Currency_Detail": list(CURRENCY_DETAIL.keys()),
    "Real_Estate": list(REAL_ESTATE_DETAIL.keys()),
}

