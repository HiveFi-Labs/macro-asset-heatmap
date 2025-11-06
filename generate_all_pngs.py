"""
全PNG画像を生成するスクリプト
"""
import logging
from app.services.heatmap_service import HeatmapService

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)


def main():
    """メイン関数"""
    logger.info("全PNG画像の生成を開始します...")
    
    heatmap_service = HeatmapService()
    
    # Overviewヒートマップを生成（時系列ヒートマップ4期間 + 日次折れ線グラフ）
    logger.info("=" * 60)
    logger.info("Overviewヒートマップを生成中...")
    logger.info("=" * 60)
    overview_files = heatmap_service.generate_overview_heatmaps()
    logger.info(f"Overview時系列ヒートマップ生成完了: {len(overview_files)}個のファイル")
    for period, path in overview_files.items():
        logger.info(f"  ✓ {period}: {path}")
    
    # Overview相関ヒートマップを生成
    logger.info("Overview相関ヒートマップを生成中...")
    overview_corr_path = heatmap_service.generate_correlation_heatmap(
        heatmap_type="overview",
        lookback_days=1095,
        method='pearson',
        min_periods=60,
        annot=False
    )
    if overview_corr_path:
        logger.info(f"  ✓ 相関ヒートマップ: {overview_corr_path}")
    else:
        logger.error("  ✗ Overview相関ヒートマップの生成に失敗しました")
    
    # Overview PCA除去折れ線グラフを生成
    logger.info("Overview PCA除去折れ線グラフを生成中...")
    overview_pca_path = heatmap_service.generate_pca_denoised_linechart(
        heatmap_type="overview",
        lookback_days=1095,
        max_assets=None,
        normalize=True,
        show_legend=True
    )
    if overview_pca_path:
        logger.info(f"  ✓ PCA除去折れ線グラフ: {overview_pca_path}")
    else:
        logger.error("  ✗ Overview PCA除去折れ線グラフの生成に失敗しました")
    
    # Detailヒートマップを生成（時系列ヒートマップ4期間 + 日次折れ線グラフ）
    logger.info("=" * 60)
    logger.info("Detailヒートマップを生成中...")
    logger.info("=" * 60)
    detail_files = heatmap_service.generate_detail_heatmaps()
    logger.info(f"Detail時系列ヒートマップ生成完了: {len(detail_files)}個のファイル")
    for period, path in detail_files.items():
        logger.info(f"  ✓ {period}: {path}")
    
    # Detail相関ヒートマップを生成
    logger.info("Detail相関ヒートマップを生成中...")
    detail_corr_path = heatmap_service.generate_correlation_heatmap(
        heatmap_type="detail",
        lookback_days=1095,
        method='pearson',
        min_periods=60,
        annot=False
    )
    if detail_corr_path:
        logger.info(f"  ✓ 相関ヒートマップ: {detail_corr_path}")
    else:
        logger.error("  ✗ Detail相関ヒートマップの生成に失敗しました")
    
    # Detail PCA除去折れ線グラフを生成
    logger.info("Detail PCA除去折れ線グラフを生成中...")
    detail_pca_path = heatmap_service.generate_pca_denoised_linechart(
        heatmap_type="detail",
        lookback_days=1095,
        max_assets=None,
        normalize=True,
        show_legend=True
    )
    if detail_pca_path:
        logger.info(f"  ✓ PCA除去折れ線グラフ: {detail_pca_path}")
    else:
        logger.error("  ✗ Detail PCA除去折れ線グラフの生成に失敗しました")
    
    # 生成結果のサマリー
    logger.info("=" * 60)
    logger.info("全PNG画像の生成が完了しました！")
    logger.info("=" * 60)
    logger.info("生成されたファイル:")
    logger.info("")
    logger.info("【Overview (static/overview/)】")
    logger.info("  - heatmap_timeseries_daily.png")
    logger.info("  - heatmap_timeseries_weekly.png")
    logger.info("  - heatmap_timeseries_monthly.png")
    logger.info("  - heatmap_timeseries_yearly.png")
    logger.info("  - correlation_heatmap.png")
    logger.info("  - linechart_daily.png")
    logger.info("  - linechart_daily_pca_denoised.png")
    logger.info("")
    logger.info("【Detail (static/detail/)】")
    logger.info("  - heatmap_timeseries_daily.png")
    logger.info("  - heatmap_timeseries_weekly.png")
    logger.info("  - heatmap_timeseries_monthly.png")
    logger.info("  - heatmap_timeseries_yearly.png")
    logger.info("  - correlation_heatmap.png")
    logger.info("  - linechart_daily.png")
    logger.info("  - linechart_daily_pca_denoised.png")
    logger.info("")
    logger.info(f"合計: 14個のPNGファイル")


if __name__ == "__main__":
    main()

