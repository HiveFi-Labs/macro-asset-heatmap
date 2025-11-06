"""
ヒートマップ生成サービス
"""
from pathlib import Path
from typing import Dict, Optional, List, Any
import pandas as pd
from app.services.data_service import DataService
from app.utils.data_loader import get_yahoo_data, YAHOO_ASSETS
from app.utils.asset_groups import (
    OVERVIEW_ASSETS,
    DETAIL_ASSETS,
    OVERVIEW_CATEGORIES,
    DETAIL_CATEGORIES
)
from app.utils.heatmap_generator import (
    calculate_historical_returns,
    generate_all_period_heatmaps,
    create_timeseries_heatmap,
    generate_daily_linechart,
    create_correlation_heatmap,
    generate_pca_denoised_cumulative_linechart
)
from app.config import settings
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class HeatmapService:
    """ヒートマップ生成サービス"""
    
    def __init__(self):
        self.data_service = DataService()
        self.output_dir = settings.STATIC_DIR
    
    def fetch_asset_group_data(
        self,
        assets: Dict[str, str],
        lookback_days: int = 1825
    ) -> pd.DataFrame:
        """
        資産グループのデータを取得
        
        Args:
            assets: dict {資産名: ティッカー}
            lookback_days: 過去何日分のデータを取得するか
        
        Returns:
            DataFrame: 価格データ
        """
        from app.utils.data_loader import get_yahoo_data
        
        end_date = datetime.today()
        start_date = end_date - timedelta(days=lookback_days)
        
        yahoo_data = get_yahoo_data(assets, start_date, end_date)
        
        if yahoo_data.empty:
            return pd.DataFrame()
        
        # 日次データに統一
        if not isinstance(yahoo_data.index, pd.DatetimeIndex):
            yahoo_data.index = pd.to_datetime(yahoo_data.index)
        
        if yahoo_data.index.tz is not None:
            yahoo_data.index = yahoo_data.index.tz_localize(None)
        
        yahoo_data = yahoo_data.resample('D').last().ffill().bfill()
        
        return yahoo_data
    
    def generate_period_heatmap(
        self,
        period_name: str,
        price_data: Optional[pd.DataFrame] = None,
        lookback_days: Optional[int] = None,
        normalize: bool = True,
        normalization_method: str = 'zscore',
        output_subdir: str = "overview"
    ) -> Optional[Path]:
        """
        特定期間の時系列ヒートマップを生成
        
        Args:
            period_name: 期間名（Daily, Weekly, Monthly, Yearly）
            price_data: 価格データ（Noneの場合は取得）
            lookback_days: 過去何日分のデータを取得するか（Noneの場合は期間別設定を使用）
        
        Returns:
            Path: 生成された画像ファイルパス（失敗時はNone）
        """
        if price_data is None:
            if lookback_days is None:
                # 期間別のlookback_daysを取得
                period_lookback_days = settings.PERIOD_LOOKBACK_DAYS
                lookback_days = period_lookback_days.get(period_name, settings.DATA_LOOKBACK_DAYS)
            price_data = self.data_service.fetch_all_data(lookback_days)
        
        if price_data.empty:
            logger.warning("価格データが空です")
            return None
        
        periods = {
            'Daily': 1,
            'Weekly': 5,
            'Monthly': 21,
            'Yearly': 252
        }
        
        if period_name not in periods:
            logger.error(f"無効な期間名: {period_name}")
            return None
        
        # 時系列リターンを計算
        historical_returns = calculate_historical_returns(price_data, {period_name: periods[period_name]})
        
        if period_name not in historical_returns or historical_returns[period_name].empty:
            logger.warning(f"{period_name}期間のデータが空です")
            return None
        
        # ファイルパスを生成
        filename = f"heatmap_timeseries_{period_name.lower()}.png"
        output_dir = self.output_dir / output_subdir
        output_dir.mkdir(parents=True, exist_ok=True)
        file_path = output_dir / filename
        
        # サンプリングは不要（既に期間単位で集約されているため）
        # ヒートマップを生成
        try:
            create_timeseries_heatmap(
                returns_data=historical_returns[period_name],
                period_name=period_name,
                save_path=file_path,
                sample_days=None,  # 期間単位で集約されているためサンプリング不要
                normalize=normalize,
                normalization_method=normalization_method
            )
            logger.info(f"{period_name}期間のヒートマップを生成: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"ヒートマップ生成エラー: {str(e)}")
            return None
    
    def generate_overview_heatmaps(
        self,
        lookback_days: Optional[int] = None,
        normalize: bool = True,
        normalization_method: str = 'zscore'
    ) -> Dict[str, Path]:
        """
        粒度大のヒートマップを生成（概要）
        
        Args:
            lookback_days: 過去何日分のデータを取得するか（Noneの場合は期間別設定を使用）
            normalize: 正規化するか
            normalization_method: 正規化方法
        
        Returns:
            Dict[str, Path]: 各期間の画像ファイルパス
        """
        logger.info("粒度大のヒートマップを生成中...")
        
        # 出力ディレクトリ
        output_dir = self.output_dir / "overview"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 期間別の設定
        periods = {
            'Daily': 1,
            'Weekly': 5,
            'Monthly': 21,
            'Yearly': 252
        }
        
        # 期間別のlookback_days
        period_lookback_days = settings.PERIOD_LOOKBACK_DAYS.copy()
        
        generated_files = {}
        
        # 各期間ごとにデータを取得してヒートマップを生成
        for period_name, period_days in periods.items():
            # 期間別のlookback_daysを取得
            period_lookback = period_lookback_days.get(period_name, settings.DATA_LOOKBACK_DAYS)
            if lookback_days is not None:
                # 明示的に指定された場合はそれを使用（ただし、期間別設定を優先）
                period_lookback = lookback_days
            
            logger.info(f"{period_name}期間のヒートマップ用データを取得中... (lookback_days: {period_lookback})")
            price_data = self.fetch_asset_group_data(OVERVIEW_ASSETS, period_lookback)
            
            if price_data.empty:
                logger.warning(f"{period_name}期間のヒートマップ用データが空です")
                continue
            
            # 日次データに統一
            if not isinstance(price_data.index, pd.DatetimeIndex):
                price_data.index = pd.to_datetime(price_data.index)
            
            if price_data.index.tz is not None:
                price_data.index = price_data.index.tz_localize(None)
            
            price_data = price_data.resample('D').last().ffill().bfill()
            
            # 時系列リターンを計算
            historical_returns = calculate_historical_returns(price_data, {period_name: period_days})
            
            if period_name not in historical_returns or historical_returns[period_name].empty:
                logger.warning(f"{period_name}期間のデータが空です")
                continue
            
            # ファイル名を生成
            filename = f"heatmap_timeseries_{period_name.lower()}.png"
            file_path = output_dir / filename
            
            # ヒートマップを生成
            try:
                create_timeseries_heatmap(
                    returns_data=historical_returns[period_name],
                    period_name=period_name,
                    save_path=file_path,
                    sample_days=None,
                    normalize=normalize,
                    normalization_method=normalization_method
                )
                logger.info(f"{period_name}期間のヒートマップを生成: {file_path}")
                generated_files[period_name] = file_path
            except Exception as e:
                logger.error(f"{period_name}期間のヒートマップ生成エラー: {str(e)}")
        
        logger.info(f"粒度大のヒートマップ生成完了: {len(generated_files)}個のファイル")
        
        # 日次折れ線グラフも生成
        try:
            daily_linechart_path = self.generate_daily_linechart(
                heatmap_type="overview",
                lookback_days=lookback_days,
                max_assets=None,
                normalize=False,
                show_legend=True
            )
            if daily_linechart_path:
                logger.info(f"日次折れ線グラフも生成: {daily_linechart_path}")
        except Exception as e:
            logger.warning(f"日次折れ線グラフの生成に失敗: {str(e)}")
        
        return generated_files
    
    def generate_detail_heatmaps(
        self,
        lookback_days: Optional[int] = None,
        normalize: bool = True,
        normalization_method: str = 'zscore'
    ) -> Dict[str, Path]:
        """
        詳細ヒートマップを生成（日本株セクター、米株セクターなど）
        
        Args:
            lookback_days: 過去何日分のデータを取得するか（Noneの場合は期間別設定を使用）
            normalize: 正規化するか
            normalization_method: 正規化方法
        
        Returns:
            Dict[str, Path]: 各期間の画像ファイルパス
        """
        logger.info("詳細ヒートマップを生成中...")
        
        # 出力ディレクトリ
        output_dir = self.output_dir / "detail"
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 期間別の設定
        periods = {
            'Daily': 1,
            'Weekly': 5,
            'Monthly': 21,
            'Yearly': 252
        }
        
        # 期間別のlookback_days
        period_lookback_days = settings.PERIOD_LOOKBACK_DAYS.copy()
        
        generated_files = {}
        
        # 各期間ごとにデータを取得してヒートマップを生成
        for period_name, period_days in periods.items():
            # 期間別のlookback_daysを取得
            period_lookback = period_lookback_days.get(period_name, settings.DATA_LOOKBACK_DAYS)
            if lookback_days is not None:
                # 明示的に指定された場合はそれを使用（ただし、期間別設定を優先）
                period_lookback = lookback_days
            
            logger.info(f"{period_name}期間の詳細ヒートマップ用データを取得中... (lookback_days: {period_lookback})")
            price_data = self.fetch_asset_group_data(DETAIL_ASSETS, period_lookback)
            
            if price_data.empty:
                logger.warning(f"{period_name}期間の詳細ヒートマップ用データが空です")
                continue
            
            # 日次データに統一
            if not isinstance(price_data.index, pd.DatetimeIndex):
                price_data.index = pd.to_datetime(price_data.index)
            
            if price_data.index.tz is not None:
                price_data.index = price_data.index.tz_localize(None)
            
            price_data = price_data.resample('D').last().ffill().bfill()
            
            # 時系列リターンを計算
            historical_returns = calculate_historical_returns(price_data, {period_name: period_days})
            
            if period_name not in historical_returns or historical_returns[period_name].empty:
                logger.warning(f"{period_name}期間のデータが空です")
                continue
            
            # ファイル名を生成
            filename = f"heatmap_timeseries_{period_name.lower()}.png"
            file_path = output_dir / filename
            
            # ヒートマップを生成
            try:
                create_timeseries_heatmap(
                    returns_data=historical_returns[period_name],
                    period_name=period_name,
                    save_path=file_path,
                    sample_days=None,
                    normalize=normalize,
                    normalization_method=normalization_method
                )
                logger.info(f"{period_name}期間の詳細ヒートマップを生成: {file_path}")
                generated_files[period_name] = file_path
            except Exception as e:
                logger.error(f"{period_name}期間の詳細ヒートマップ生成エラー: {str(e)}")
        
        logger.info(f"詳細ヒートマップ生成完了: {len(generated_files)}個のファイル")
        
        # 日次折れ線グラフも生成
        try:
            daily_linechart_path = self.generate_daily_linechart(
                heatmap_type="detail",
                lookback_days=lookback_days,
                max_assets=None,
                normalize=False,
                show_legend=True
            )
            if daily_linechart_path:
                logger.info(f"日次折れ線グラフも生成: {daily_linechart_path}")
        except Exception as e:
            logger.warning(f"日次折れ線グラフの生成に失敗: {str(e)}")
        
        return generated_files
    
    def get_heatmap_path(self, period_name: str, heatmap_type: str = "overview") -> Optional[Path]:
        """
        既存のヒートマップ画像のパスを取得
        
        Args:
            period_name: 期間名（Daily, Weekly, Monthly, Yearly）
            heatmap_type: ヒートマップタイプ（"overview" または "detail"）
        
        Returns:
            Path: 画像ファイルパス（存在しない場合はNone）
        """
        subdir = "overview" if heatmap_type == "overview" else "detail"
        filename = f"heatmap_timeseries_{period_name.lower()}.png"
        file_path = self.output_dir / subdir / filename
        
        if file_path.exists():
            return file_path
        else:
            return None
    
    def get_heatmap_files_list(
        self,
        heatmap_type: str = "detail"
    ) -> List[Dict[str, Any]]:
        """
        ヒートマップファイルのリストを取得（表示順序に従って）
        
        Args:
            heatmap_type: ヒートマップタイプ（"overview" または "detail"）
        
        Returns:
            List[Dict]: ファイル情報のリスト（period, filename, path, exists）
        """
        # 表示順序を取得
        if heatmap_type == "detail":
            display_order = settings.DETAIL_PERIOD_DISPLAY_ORDER
        else:
            display_order = settings.OVERVIEW_PERIOD_DISPLAY_ORDER
        
        subdir = "overview" if heatmap_type == "overview" else "detail"
        files_list = []
        
        # 表示順序に従ってファイル情報を収集
        for period in display_order:
            filename = f"heatmap_timeseries_{period.lower()}.png"
            file_path = self.output_dir / subdir / filename
            
            files_list.append({
                "period": period,
                "filename": filename,
                "path": file_path,
                "exists": file_path.exists()
            })
        
        return files_list
    
    def generate_daily_linechart(
        self,
        heatmap_type: str = "overview",
        lookback_days: Optional[int] = None,
        max_assets: Optional[int] = None,
        normalize: bool = False,
        show_legend: bool = True
    ) -> Optional[Path]:
        """
        日次リターンの折れ線グラフを生成
        
        Args:
            heatmap_type: ヒートマップタイプ（"overview" または "detail"）
            lookback_days: 過去何日分のデータを取得するか（Noneの場合は期間別設定を使用）
            max_assets: 表示する資産の最大数（Noneの場合は全て表示）
            normalize: 正規化するか
            show_legend: 凡例を表示するか
        
        Returns:
            Path: 生成された画像ファイルパス（失敗時はNone）
        """
        logger.info(f"{heatmap_type}の日次折れ線グラフを生成中...")
        
        # 資産グループを選択
        if heatmap_type == "overview":
            assets = OVERVIEW_ASSETS
        else:
            assets = DETAIL_ASSETS
        
        # lookback_daysを取得（デフォルトは3年=約1095日）
        if lookback_days is None:
            lookback_days = 1095
        
        # データを取得
        price_data = self.fetch_asset_group_data(assets, lookback_days)
        
        if price_data.empty:
            logger.warning("価格データが空です")
            return None
        
        # 日次データに統一
        if not isinstance(price_data.index, pd.DatetimeIndex):
            price_data.index = pd.to_datetime(price_data.index)
        
        if price_data.index.tz is not None:
            price_data.index = price_data.index.tz_localize(None)
        
        price_data = price_data.resample('D').last().ffill().bfill()
        
        # 折れ線グラフを生成
        try:
            file_path = generate_daily_linechart(
                price_data=price_data,
                output_dir=self.output_dir,
                output_subdir=heatmap_type,
                max_assets=max_assets,
                normalize=normalize,
                show_legend=show_legend
            )
            if file_path:
                logger.info(f"{heatmap_type}の日次折れ線グラフを生成: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"日次折れ線グラフ生成エラー: {str(e)}")
            return None
    
    def get_linechart_path(self, heatmap_type: str = "overview") -> Optional[Path]:
        """
        既存の折れ線グラフ画像のパスを取得
        
        Args:
            heatmap_type: ヒートマップタイプ（"overview" または "detail"）
        
        Returns:
            Path: 画像ファイルパス（存在しない場合はNone）
        """
        subdir = "overview" if heatmap_type == "overview" else "detail"
        filename = "linechart_daily.png"
        file_path = self.output_dir / subdir / filename
        
        if file_path.exists():
            return file_path
        else:
            return None

    def generate_correlation_heatmap(
        self,
        heatmap_type: str = "overview",
        lookback_days: Optional[int] = None,
        method: str = 'pearson',
        min_periods: int = 60,
        annot: bool = False
    ) -> Optional[Path]:
        """
        相関ヒートマップを生成（資産間の相関、日次リターンベース）
        
        Args:
            heatmap_type: "overview" または "detail"
            lookback_days: 取得日数（Noneの場合は3年=約1095日）
            method: 相関係数の種類
            min_periods: 相関計算に必要な最小観測数
            annot: 相関係数を表示するか
        """
        logger.info(f"{heatmap_type}の相関ヒートマップを生成中...")
        assets = OVERVIEW_ASSETS if heatmap_type == "overview" else DETAIL_ASSETS
        if lookback_days is None:
            lookback_days = 1095
        price_data = self.fetch_asset_group_data(assets, lookback_days)
        if price_data.empty:
            logger.warning("価格データが空です")
            return None

    def generate_pca_denoised_linechart(
        self,
        heatmap_type: str = "overview",
        lookback_days: Optional[int] = None,
        max_assets: Optional[int] = None,
        normalize: bool = True,
        show_legend: bool = True
    ) -> Optional[Path]:
        """
        第1主成分(PC1)を除去した残差の累積リターン折れ線を生成
        """
        logger.info(f"{heatmap_type}のPC1除去累積リターンを生成中...")
        assets = OVERVIEW_ASSETS if heatmap_type == "overview" else DETAIL_ASSETS
        if lookback_days is None:
            lookback_days = 1095
        price_data = self.fetch_asset_group_data(assets, lookback_days)
        if price_data.empty:
            logger.warning("価格データが空です")
            return None
        # 念のため日次に整形
        if not isinstance(price_data.index, pd.DatetimeIndex):
            price_data.index = pd.to_datetime(price_data.index)
        if price_data.index.tz is not None:
            price_data.index = price_data.index.tz_localize(None)
        price_data = price_data.resample('D').last().ffill().bfill()

        try:
            file_path = generate_pca_denoised_cumulative_linechart(
                price_data=price_data,
                output_dir=self.output_dir,
                output_subdir=("overview" if heatmap_type == "overview" else "detail"),
                max_assets=max_assets,
                normalize=normalize,
                show_legend=show_legend
            )
            if file_path:
                logger.info(f"PC1除去累積リターンを生成: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"PC1除去折れ線生成エラー: {str(e)}")
            return None
        # 念のため日次に整形
        if not isinstance(price_data.index, pd.DatetimeIndex):
            price_data.index = pd.to_datetime(price_data.index)
        if price_data.index.tz is not None:
            price_data.index = price_data.index.tz_localize(None)
        price_data = price_data.resample('D').last().ffill().bfill()

        # 出力先
        output_subdir = "overview" if heatmap_type == "overview" else "detail"
        output_dir = self.output_dir / output_subdir
        output_dir.mkdir(parents=True, exist_ok=True)
        file_path = output_dir / "correlation_heatmap.png"

        try:
            create_correlation_heatmap(
                price_data=price_data,
                title=f"Asset Correlation Heatmap ({output_subdir.capitalize()})",
                save_path=file_path,
                method=method,
                min_periods=min_periods,
                annot=annot
            )
            logger.info(f"相関ヒートマップを生成: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"相関ヒートマップ生成エラー: {str(e)}")
            return None

