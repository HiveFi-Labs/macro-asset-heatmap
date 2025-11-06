"""
時系列ヒートマップ生成ユーティリティ
"""
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Dict, Optional
import warnings

warnings.filterwarnings('ignore')

# ティッカーコードをわかりやすい名前に変換するためのユーティリティ
from app.utils.asset_descriptions import get_asset_description
from app.utils.data_loader import YAHOO_ASSETS
from app.utils.asset_groups import OVERVIEW_ASSETS, DETAIL_ASSETS


def get_display_name(asset_key: str) -> str:
    """
    資産キー（ティッカーコードまたは資産名）をわかりやすい表示名に変換
    
    Args:
        asset_key: 資産キー（ティッカーコードまたは資産名）
    
    Returns:
        str: わかりやすい表示名
    """
    # すべての資産定義を統合（YAHOO_ASSETS + OVERVIEW_ASSETS + DETAIL_ASSETS）
    all_assets = {**YAHOO_ASSETS, **OVERVIEW_ASSETS, **DETAIL_ASSETS}
    
    # ティッカーコード→資産名の逆引き辞書を作成
    ticker_to_name = {ticker: name for name, ticker in all_assets.items()}
    
    # ティッカーコードか資産名かを判断
    asset_name = None
    ticker = None
    
    if asset_key in all_assets:
        # 資産名として存在する場合
        asset_name = asset_key
        ticker = all_assets[asset_key]
    elif asset_key in ticker_to_name:
        # ティッカーコードとして存在する場合
        asset_name = ticker_to_name[asset_key]
        ticker = asset_key
    else:
        # どちらでもない場合、そのまま使用
        return asset_key
    
    # まず、資産名から説明を取得（asset_groups.pyの資産名）
    description = get_asset_description(asset_name)
    
    # 説明が見つからない場合、ティッカーコードから逆引きしてYAHOO_ASSETSの資産名を取得
    if not description and ticker:
        yahoo_ticker_to_name = {t: n for n, t in YAHOO_ASSETS.items()}
        if ticker in yahoo_ticker_to_name:
            yahoo_asset_name = yahoo_ticker_to_name[ticker]
            description = get_asset_description(yahoo_asset_name)
            if description:
                # YAHOO_ASSETSの資産名から説明が見つかった場合、それを使用
                pass
    
    # 表示名を取得（優先順位：short_name > name > ティッカーコード > その他）
    display_name = None
    
    # まず、short_nameフィールドをチェック（最も優先）
    if description and 'short_name' in description:
        display_name = description['short_name']
    
    # short_nameがない場合、nameフィールドをチェック
    if not display_name and description and 'name' in description:
        name_field = description['name']
        # 資産名が短くてわかりやすい場合（例：Nikkei225など）はそれを優先
        if name_field and len(name_field) <= 15 and not any(char in name_field for char in [' ', '　']):
            display_name = name_field
    
    # nameフィールドがない、または長すぎる場合は、ティッカーコードを使用
    if not display_name and ticker:
        # ティッカーコードから特殊文字を除去（^DJI → DJI、^N225 → N225）
        clean_ticker = ticker.replace('^', '').replace('=', '').replace('.', '').replace('-USD', '')
        # 特殊文字を除去したティッカーが短くてわかりやすい場合は使用
        if clean_ticker and len(clean_ticker) <= 10 and not any(char in clean_ticker for char in ['/', '-']):
            display_name = clean_ticker
    
    # それでも表示名がない場合は、フォールバック
    if not display_name:
        if description and 'full_name_jp' in description:
            display_name = description['full_name_jp']
        elif description and 'full_name_en' in description:
            display_name = description['full_name_en']
        else:
            # 説明が見つからない場合は、資産名をそのまま使用
            display_name = asset_name
    
    # アンダースコアをハイフンに変換（JP_Mining → JP-Mining）
    display_name = display_name.replace('_', '-')
    
    # 為替レートの順序を変更（USD/JPY → JPY/USD）
    if display_name == 'USD/JPY' or display_name == 'USDJPY':
        display_name = 'JPY/USD'
    elif display_name == 'EUR/USD':
        display_name = 'EUR/USD'  # そのまま
    elif display_name == 'GBP/USD':
        display_name = 'GBP/USD'  # そのまま
    elif display_name == 'AUD/USD':
        display_name = 'AUD/USD'  # そのまま
    
    # 不要な接尾辞を削除（Gold_JPY → Gold など）
    # ただし、USD/JPY のような為替レートは保持
    if display_name.endswith('-JPY') and '/' not in display_name:
        display_name = display_name.replace('-JPY', '')
    elif display_name.endswith('_JPY') and '/' not in display_name:
        display_name = display_name.replace('_JPY', '')
    
    return display_name


def normalize_returns(returns_data: pd.DataFrame, method: str = 'zscore') -> pd.DataFrame:
    """
    リターンデータを正規化（各資産のボラティリティを考慮）
    
    Args:
        returns_data: DataFrame (資産名 × 日付、リターン値)
        method: 正規化方法 ('zscore', 'minmax', 'robust')
    
    Returns:
        DataFrame: 正規化されたリターンデータ
    """
    normalized_data = returns_data.copy()
    
    if method == 'zscore':
        # Z-score正規化（標準化）: (x - mean) / std
        # 各資産ごとに平均と標準偏差で正規化
        for asset in returns_data.index:
            asset_returns = returns_data.loc[asset]
            # Seriesの場合、.mean()と.std()はスカラー値を返す
            mean_val = asset_returns.mean()
            std_val = asset_returns.std()
            # numpyスカラー値またはfloatに変換（pandas Seriesの場合は.iloc[0]を使用）
            if isinstance(mean_val, pd.Series):
                mean = float(mean_val.iloc[0])
            elif hasattr(mean_val, 'item'):
                try:
                    mean = mean_val.item()
                except (ValueError, AttributeError):
                    mean = float(mean_val)
            else:
                mean = float(mean_val)
            
            if isinstance(std_val, pd.Series):
                std = float(std_val.iloc[0])
            elif hasattr(std_val, 'item'):
                try:
                    std = std_val.item()
                except (ValueError, AttributeError):
                    std = float(std_val)
            else:
                std = float(std_val)
            
            if std > 0:
                normalized_data.loc[asset] = (asset_returns - mean) / std
            else:
                normalized_data.loc[asset] = 0
    
    elif method == 'minmax':
        # Min-Max正規化: (x - min) / (max - min)
        # 各資産ごとに最小値と最大値で正規化
        for asset in returns_data.index:
            asset_returns = returns_data.loc[asset]
            # numpyスカラー値またはfloatに変換（pandas Seriesの場合は.iloc[0]を使用）
            min_val_raw = asset_returns.min()
            max_val_raw = asset_returns.max()
            if isinstance(min_val_raw, pd.Series):
                min_val = float(min_val_raw.iloc[0])
            elif hasattr(min_val_raw, 'item'):
                try:
                    min_val = min_val_raw.item()
                except (ValueError, AttributeError):
                    min_val = float(min_val_raw)
            else:
                min_val = float(min_val_raw)
            
            if isinstance(max_val_raw, pd.Series):
                max_val = float(max_val_raw.iloc[0])
            elif hasattr(max_val_raw, 'item'):
                try:
                    max_val = max_val_raw.item()
                except (ValueError, AttributeError):
                    max_val = float(max_val_raw)
            else:
                max_val = float(max_val_raw)
            
            if max_val - min_val > 0:
                normalized_data.loc[asset] = (asset_returns - min_val) / (max_val - min_val)
            else:
                normalized_data.loc[asset] = 0
    
    elif method == 'robust':
        # ロバスト正規化: (x - median) / IQR
        # 各資産ごとに中央値と四分位範囲で正規化
        for asset in returns_data.index:
            asset_returns = returns_data.loc[asset]
            # numpyスカラー値またはfloatに変換（pandas Seriesの場合は.iloc[0]を使用）
            median_raw = asset_returns.median()
            q75_raw = asset_returns.quantile(0.75)
            q25_raw = asset_returns.quantile(0.25)
            if isinstance(median_raw, pd.Series):
                median = float(median_raw.iloc[0])
            elif hasattr(median_raw, 'item'):
                try:
                    median = median_raw.item()
                except (ValueError, AttributeError):
                    median = float(median_raw)
            else:
                median = float(median_raw)
            
            if isinstance(q75_raw, pd.Series):
                q75 = float(q75_raw.iloc[0])
            elif hasattr(q75_raw, 'item'):
                try:
                    q75 = q75_raw.item()
                except (ValueError, AttributeError):
                    q75 = float(q75_raw)
            else:
                q75 = float(q75_raw)
            
            if isinstance(q25_raw, pd.Series):
                q25 = float(q25_raw.iloc[0])
            elif hasattr(q25_raw, 'item'):
                try:
                    q25 = q25_raw.item()
                except (ValueError, AttributeError):
                    q25 = float(q25_raw)
            else:
                q25 = float(q25_raw)
            iqr = q75 - q25
            
            if iqr > 0:
                normalized_data.loc[asset] = (asset_returns - median) / iqr
            else:
                normalized_data.loc[asset] = 0
    
    return normalized_data

# 日本語フォント設定（必要に応じて）
plt.rcParams['font.family'] = 'DejaVu Sans'


def create_correlation_heatmap(
    price_data: pd.DataFrame,
    title: Optional[str] = None,
    save_path: Optional[Path] = None,
    figsize: tuple = (14, 12),
    method: str = 'pearson',
    min_periods: int = 60,
    annot: bool = False
) -> None:
    """
    資産間の相関ヒートマップを作成
    - 入力は価格データ（日次、列=資産名）
    - 日次リターンに変換した上で相関行列を計算
    
    Args:
        price_data: DataFrame (日次価格データ、列=資産名)
        title: 図タイトル
        save_path: 保存パス
        figsize: 図サイズ
        method: 相関係数の種類（'pearson'|'spearman'|'kendall'）
        min_periods: 相関計算に必要な最小観測数
        annot: ヒートマップに相関値を表示するか
    """
    if price_data.empty:
        raise ValueError("データが空です")
    # 日次リターン（%）に変換
    returns = price_data.pct_change(1).dropna(how='all')
    # 相関行列を計算
    corr = returns.corr(method=method, min_periods=min_periods)
    # 資産名を表示名に変換
    renamed_cols = {col: get_display_name(col) for col in corr.columns}
    corr = corr.rename(index=renamed_cols, columns=renamed_cols)
    # 並びを安定させるため名前でソート
    corr = corr.loc[sorted(corr.index), sorted(corr.columns)]

    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(
        corr,
        vmin=-1, vmax=1,
        center=0,
        cmap='RdBu_r',
        square=True,
        linewidths=0.5,
        linecolor='white',
        annot=annot,
        fmt='.2f',
        cbar_kws={'label': 'Correlation'},
        ax=ax
    )
    plt.title(title or 'Asset Correlation Heatmap (Daily Returns)', fontsize=16, fontweight='bold', pad=20)
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
    else:
        plt.close()


def calculate_historical_returns(
    price_data: pd.DataFrame,
    periods: Dict[str, int] = {'Daily': 1, 'Weekly': 5, 'Monthly': 21, 'Yearly': 252}
) -> Dict[str, pd.DataFrame]:
    """
    ヒストリカルデータから各期間の時系列リターンを計算
    
    Args:
        price_data: DataFrame (日次価格データ、インデックスは日付)
        periods: dict {期間名: 日数}
    
    Returns:
        Dict[str, pd.DataFrame]: 各期間の時系列リターン（資産名 × 期間単位）
    """
    historical_returns = {}
    
    for period_name, days in periods.items():
        # 各時点でのリターンを計算
        returns = price_data.pct_change(days) * 100
        
        # 期間ごとに集約
        if period_name == 'Daily':
            # 日単位：そのまま
            aggregated_returns = returns
        elif period_name == 'Weekly':
            # 週単位：週ごとに集約（週の最終日を使用）
            aggregated_returns = returns.resample('W').last()
        elif period_name == 'Monthly':
            # 月単位：月ごとに集約（月の最終日を使用）
            aggregated_returns = returns.resample('M').last()
        elif period_name == 'Yearly':
            # 年単位：年ごとに集約（年の最終日を使用）
            aggregated_returns = returns.resample('Y').last()
        else:
            # その他はそのまま
            aggregated_returns = returns
        
        # 転置（資産名 × 期間）
        aggregated_returns = aggregated_returns.T
        
        historical_returns[period_name] = aggregated_returns
    
    return historical_returns


def create_timeseries_heatmap(
    returns_data: pd.DataFrame,
    period_name: str,
    title: Optional[str] = None,
    save_path: Optional[Path] = None,
    figsize: tuple = (16, 10),
    sample_days: Optional[int] = None,
    normalize: bool = True,
    normalization_method: str = 'zscore'
) -> None:
    """
    時系列ヒートマップを作成
    
    Args:
        returns_data: DataFrame (資産名 × 日付、リターン値)
        period_name: 期間名（Daily, Weekly, Monthly, Yearly）
        title: タイトル（Noneの場合は自動生成）
        save_path: 保存パス
        figsize: 図のサイズ
        sample_days: サンプリング日数（Noneの場合は全データ、指定した場合はその日数ごとにサンプル）
    """
    if returns_data.empty:
        raise ValueError("データが空です")
    
    # サンプリング（表示を軽くするため）
    if sample_days:
        # 指定日数ごとにサンプル
        col_indices = list(range(0, len(returns_data.columns), sample_days))
        returns_data = returns_data.iloc[:, col_indices]
    
    # タイトルを生成
    if title is None:
        title = f"Asset Returns Heatmap - {period_name} Period"
    
    # 図を作成
    fig, ax = plt.subplots(figsize=figsize)
    
    # ヒートマップを作成
    # データは既に資産名 × 日付の形式（転置不要）
    heatmap_data = returns_data.copy()
    
    # 資産名をわかりやすい表示名に変換
    display_names = {asset_key: get_display_name(asset_key) for asset_key in heatmap_data.index}
    heatmap_data.index = heatmap_data.index.map(display_names)
    
    # 正規化（各資産のボラティリティを考慮）
    if normalize:
        heatmap_data = normalize_returns(heatmap_data, method=normalization_method)
    
    # 期間ラベルをフォーマット
    if isinstance(heatmap_data.columns, pd.DatetimeIndex):
        if period_name == 'Daily':
            # 日単位：YYYY-MM-DD
            heatmap_data.columns = heatmap_data.columns.strftime('%Y-%m-%d')
        elif period_name == 'Weekly':
            # 週単位：YY MMM W# (例: 24 Jan W1)
            # 週の最終日から、その週の開始日（月曜日）を計算し、月の何週目かを決定
            def format_weekly_label(date):
                # 週の開始日（月曜日）を計算
                days_since_monday = date.weekday()  # 0=Monday, 6=Sunday
                week_start = date - pd.Timedelta(days=days_since_monday)
                
                # 週の最終日（date）が属する月を基準にする
                target_month = date.month
                target_year = date.year
                
                # その月の最初の日を取得
                month_start = pd.Timestamp(year=target_year, month=target_month, day=1)
                
                # 月の最初の週の開始日（月曜日）を計算
                days_since_monday_first = month_start.weekday()
                first_week_start = month_start - pd.Timedelta(days=days_since_monday_first)
                
                # 週の開始日が前月に属する場合は、その月の最初の週として扱う
                if week_start < first_week_start:
                    week_start = first_week_start
                
                # 週の開始日から月の最初の週の開始日までの週数を計算
                days_diff = (week_start - first_week_start).days
                week_of_month = min((days_diff // 7) + 1, 4)
                
                # 年を下2桁で取得
                year_short = date.strftime('%y')
                
                # 月名を3文字で取得（例: Jan, Feb）
                month_short = date.strftime('%b')
                
                # フォーマット: "24 Jan W1"
                return f"{year_short} {month_short} W{week_of_month}"
            
            heatmap_data.columns = heatmap_data.columns.map(format_weekly_label)
        elif period_name == 'Monthly':
            # 月単位：YYYY-MM
            heatmap_data.columns = heatmap_data.columns.strftime('%Y-%m')
        elif period_name == 'Yearly':
            # 年単位：YYYY
            heatmap_data.columns = heatmap_data.columns.strftime('%Y')
        else:
            # デフォルト：YYYY-MM-DD
            heatmap_data.columns = heatmap_data.columns.strftime('%Y-%m-%d')
    
    # ヒートマップ描画
    # 日付が多い場合は間引く（X軸）
    xtick_step = max(1, len(heatmap_data.columns) // 50) if len(heatmap_data.columns) > 50 else 1
    # 資産数が多い場合は間引く（Y軸）
    ytick_step = max(1, len(heatmap_data) // 30) if len(heatmap_data) > 30 else 1
    
    sns.heatmap(
        heatmap_data,
        annot=False,  # 時系列データが多いため注釈は非表示
        cmap="RdYlGn",
        center=0,
        cbar_kws={"label": "Normalized Return" if normalize else "Return (%)"},
        linewidths=0.1,
        linecolor='gray',
        xticklabels=xtick_step,
        yticklabels=ytick_step,
        ax=ax
    )
    
    # タイトルに正規化情報を追加
    if normalize:
        method_names = {
            'zscore': 'Z-score Normalized',
            'minmax': 'Min-Max Normalized',
            'robust': 'Robust Normalized'
        }
        norm_label = method_names.get(normalization_method, 'Normalized')
        if title:
            title = f"{title} ({norm_label})"
        else:
            title = f"Asset Returns Heatmap - {period_name} Period ({norm_label})"
    
    # X軸ラベルを期間単位に応じて設定
    xlabel_map = {
        'Daily': 'Date (Daily)',
        'Weekly': 'Week',
        'Monthly': 'Month',
        'Yearly': 'Year'
    }
    xlabel = xlabel_map.get(period_name, 'Date')
    
    plt.title(title, fontsize=16, fontweight='bold', pad=20)
    plt.xlabel(xlabel, fontsize=12)
    plt.ylabel("Asset", fontsize=12)
    plt.xticks(rotation=45, ha='right')
    plt.yticks(rotation=0)
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
    else:
        plt.close()
        # 保存パスが指定されていない場合は表示しない（バックエンド用途）


def generate_all_period_heatmaps(
    price_data: pd.DataFrame,
    output_dir: Path,
    periods: Dict[str, int] = {'Daily': 1, 'Weekly': 5, 'Monthly': 21, 'Yearly': 252},
    sample_days: Optional[Dict[str, int]] = None,
    normalize: bool = True,
    normalization_method: str = 'zscore'
) -> Dict[str, Path]:
    """
    全期間の時系列ヒートマップを生成
    
    Args:
        price_data: DataFrame (日次価格データ)
        output_dir: 出力ディレクトリ
        periods: dict {期間名: 日数}
        sample_days: dict {期間名: サンプリング日数}（Noneの場合は全データ使用）
    
    Returns:
        Dict[str, Path]: 各期間の画像ファイルパス
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # サンプリングは不要（既に期間単位で集約されているため）
    # ただし、表示が多すぎる場合は調整可能
    sample_days = None  # 期間単位で集約されているためサンプリング不要
    
    # 時系列リターンを計算
    historical_returns = calculate_historical_returns(price_data, periods)
    
    # 正規化方法名
    method_names = {
        'zscore': 'Z-score Normalized',
        'minmax': 'Min-Max Normalized',
        'robust': 'Robust Normalized'
    }
    
    # 各期間のヒートマップを生成
    generated_files = {}
    
    for period_name, returns_data in historical_returns.items():
        if returns_data.empty:
            continue
        
        # ファイル名を生成
        filename = f"heatmap_timeseries_{period_name.lower()}.png"
        file_path = output_dir / filename
        
        # サンプリングは不要（既に期間単位で集約されているため）
        # ヒートマップを生成
        norm_suffix = f" ({method_names.get(normalization_method, 'Normalized')})" if normalize else ""
        create_timeseries_heatmap(
            returns_data=returns_data,
            period_name=period_name,
            title=f"Historical Asset Returns Heatmap - {period_name} Period{norm_suffix}",
            save_path=file_path,
            sample_days=None,  # 期間単位で集約されているためサンプリング不要
            normalize=normalize,
            normalization_method=normalization_method
        )
        
        generated_files[period_name] = file_path
    
    return generated_files


def create_daily_linechart(
    returns_data: pd.DataFrame,
    title: Optional[str] = None,
    save_path: Optional[Path] = None,
    figsize: tuple = (16, 10),
    max_assets: Optional[int] = None,
    normalize: bool = False,
    show_legend: bool = True
) -> None:
    """
    日次リターンの折れ線グラフを作成
    
    Args:
        returns_data: DataFrame (資産名 × 日付、リターン値)
        title: タイトル（Noneの場合は自動生成）
        save_path: 保存パス
        figsize: 図のサイズ
        max_assets: 表示する資産の最大数（Noneの場合は全て表示）
        normalize: 正規化するか（デフォルトはFalse）
        show_legend: 凡例を表示するか
    """
    if returns_data.empty:
        raise ValueError("データが空です")
    
    # タイトルを生成
    if title is None:
        title = "Daily Asset Returns - Line Chart"
    
    # 資産数が多い場合は制限
    if max_assets and len(returns_data) > max_assets:
        # リターンの標準偏差が大きい順に選択（ボラティリティが高い資産を優先）
        asset_std = returns_data.std(axis=1).sort_values(ascending=False)
        selected_assets = asset_std.head(max_assets).index
        returns_data = returns_data.loc[selected_assets]
    
    # 資産名をわかりやすい表示名に変換
    display_names = {asset_key: get_display_name(asset_key) for asset_key in returns_data.index}
    returns_data.index = returns_data.index.map(display_names)
    
    # 正規化（オプション）
    if normalize:
        returns_data = normalize_returns(returns_data, method='zscore')
    
    # 図を作成
    fig, ax = plt.subplots(figsize=figsize)
    
    # 日付列をDatetimeIndexに変換（まだの場合）
    if not isinstance(returns_data.columns, pd.DatetimeIndex):
        returns_data.columns = pd.to_datetime(returns_data.columns)
    
    # カラーマップ（資産数が多い場合は色を自動生成）
    num_assets = len(returns_data)
    if num_assets <= 10:
        # 少ない場合は色を明示的に設定
        colors = plt.cm.tab10(np.linspace(0, 1, min(10, num_assets)))
    elif num_assets <= 20:
        # 20以下はtab20を使用（鮮やかな色）
        colors = plt.cm.tab20(np.linspace(0, 1, num_assets))
    else:
        # それ以上は鮮やかな色のカラーマップを使用
        colors = plt.cm.Dark2(np.linspace(0, 1, min(8, num_assets)))
        # 8色以上が必要な場合は繰り返し使用し、色を少し調整
        if num_assets > 8:
            base_colors = plt.cm.Dark2(np.linspace(0, 1, 8))
            colors = []
            for i in range(num_assets):
                base_color = base_colors[i % 8]
                # 色を少し変える（明度を調整）
                if i >= 8:
                    base_color = base_color * 0.8  # 少し暗くする
                colors.append(base_color)
    
    # 各資産の折れ線を描画
    for idx, (asset_name, asset_returns) in enumerate(returns_data.iterrows()):
        ax.plot(
            asset_returns.index,
            asset_returns.values,
            label=asset_name,
            color=colors[idx % len(colors)],
            linewidth=2.0,
            alpha=0.9
        )
    
    # ゼロラインを追加
    ax.axhline(y=0, color='black', linestyle='--', linewidth=0.8, alpha=0.5)
    
    # ラベルとタイトル
    ax.set_xlabel('Date', fontsize=12)
    ylabel = 'Normalized Return' if normalize else 'Return (%)'
    ax.set_ylabel(ylabel, fontsize=12)
    ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
    
    # グリッドを追加
    ax.grid(True, alpha=0.3, linestyle='--')
    
    # X軸の日付フォーマット
    ax.tick_params(axis='x', rotation=45)
    fig.autofmt_xdate()
    
    # 凡例を表示（資産数に応じて配置と列数を調整）
    if show_legend:
        if num_assets <= 20:
            ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=8, ncol=1)
        else:
            # 資産数が多い場合は下部に複数列で配置
            # 15資産/列を目安に列数を決定（最大6列）
            import math
            ncol = max(2, min(6, math.ceil(num_assets / 15)))
            fig.legend(
                loc='upper center',
                bbox_to_anchor=(0.5, -0.06),
                fontsize=7,
                ncol=ncol,
                frameon=False
            )
    
    plt.tight_layout()
    
    if save_path:
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        plt.close()
    else:
        plt.close()


def generate_daily_linechart(
    price_data: pd.DataFrame,
    output_dir: Path,
    output_subdir: str = "overview",
    max_assets: Optional[int] = None,
    normalize: bool = False,
    show_legend: bool = True
) -> Optional[Path]:
    """
    日次リターンの折れ線グラフを生成
    
    Args:
        price_data: DataFrame (日次価格データ)
        output_dir: 出力ディレクトリ
        output_subdir: 出力サブディレクトリ（"overview" または "detail"）
        max_assets: 表示する資産の最大数（Noneの場合は全て表示）
        normalize: 正規化するか
        show_legend: 凡例を表示するか
    
    Returns:
        Path: 生成された画像ファイルパス
    """
    if price_data.empty:
        return None


def remove_pc1_from_returns(returns: pd.DataFrame) -> pd.DataFrame:
    """
    標準化した日次リターンから第1主成分(PC1)を除去し、元スケールに戻した残差リターンを返す。
    - returns: DataFrame (日付 × 資産), 値はリターン(小数、例 0.01=1%)
    """
    # 資産列を安定化（列順）
    returns = returns.copy()
    returns = returns.loc[:, sorted(returns.columns)]
    # 欠損除去
    R = returns.fillna(0.0)
    # 標準化
    mu = R.mean(axis=0)
    sigma = R.std(axis=0).replace(0, np.nan)
    Z = (R - mu) / sigma
    Z = Z.replace([np.inf, -np.inf], 0.0).fillna(0.0)
    # 相関行列に対する固有分解
    C = Z.corr().fillna(0.0).values
    # 対称行列として固有分解
    eigvals, eigvecs = np.linalg.eigh(C)
    # 最大固有値の固有ベクトル（第1主成分）
    v1 = eigvecs[:, np.argmax(eigvals)]
    # スコア s_t = Z @ v1
    s = Z.values @ v1
    # PC1成分 P = s v1^T
    P = np.outer(s, v1)
    Z_perp = Z.values - P
    # 元スケールへ（平均は加えず、共通因子のみ除去）
    R_perp = (Z_perp * sigma.values)
    R_perp_df = pd.DataFrame(R_perp, index=R.index, columns=Z.columns)
    return R_perp_df


def generate_pca_denoised_cumulative_linechart(
    price_data: pd.DataFrame,
    output_dir: Path,
    output_subdir: str = "overview",
    max_assets: Optional[int] = None,
    normalize: bool = True,
    show_legend: bool = True
) -> Optional[Path]:
    """
    日次リターンからPC1を除去した残差を累積化し、折れ線グラフを保存する。
    正規化表示はオプション（デフォルトTrue）。
    """
    if price_data.empty:
        return None
    daily_returns = price_data.pct_change(1)
    # PC1除去（残差）
    resid_returns = remove_pc1_from_returns(daily_returns)
    # 累積リターン(%)
    cumulative_returns = (1 + resid_returns).cumprod() - 1
    cumulative_returns_percent = cumulative_returns * 100
    returns_for_plot = cumulative_returns_percent.T
    if returns_for_plot.empty:
        return None
    output_subdir_path = output_dir / output_subdir
    output_subdir_path.mkdir(parents=True, exist_ok=True)
    file_path = output_subdir_path / "linechart_daily_pca_denoised.png"
    try:
        title = f"Cumulative Returns (PC1-Removed) - {output_subdir.capitalize()}"
        create_daily_linechart(
            returns_data=returns_for_plot,
            title=title,
            save_path=file_path,
            max_assets=max_assets,
            normalize=normalize,
            show_legend=show_legend
        )
        return file_path
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"PC1除去折れ線グラフ生成エラー: {str(e)}")
        return None
    
    # 日次リターンを計算 → 累積リターン(%)に変換
    daily_returns = price_data.pct_change(1)
    cumulative_returns = (1 + daily_returns).cumprod() - 1
    cumulative_returns_percent = cumulative_returns * 100
    
    # 転置（資産名 × 日付）
    daily_returns = cumulative_returns_percent.T
    
    if daily_returns.empty:
        return None
    
    # 出力ディレクトリを作成
    output_subdir_path = output_dir / output_subdir
    output_subdir_path.mkdir(parents=True, exist_ok=True)
    
    # ファイル名を生成
    filename = f"linechart_daily.png"
    file_path = output_subdir_path / filename
    
    # 折れ線グラフを生成
    try:
        title = f"Cumulative Returns - Line Chart ({output_subdir.capitalize()})"
        create_daily_linechart(
            returns_data=daily_returns,
            title=title,
            save_path=file_path,
            max_assets=max_assets,
            normalize=normalize,
            show_legend=show_legend
        )
        return file_path
    except Exception as e:
        import logging
        logger = logging.getLogger(__name__)
        logger.error(f"折れ線グラフ生成エラー: {str(e)}")
        return None

