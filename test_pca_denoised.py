"""
PC1除去の累積リターン折れ線を生成するスクリプト
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.heatmap_service import HeatmapService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def main():
    service = HeatmapService()

    logger.info("OverviewのPC1除去累積リターンを生成中...")
    overview_path = service.generate_pca_denoised_linechart(
        heatmap_type="overview",
        lookback_days=1095,
        max_assets=None,
        normalize=True,
        show_legend=True,
    )
    if overview_path:
        logger.info(f"✓ Overview PC1除去: {overview_path}")
    else:
        logger.error("✗ Overview PC1除去の生成に失敗しました")

    logger.info("DetailのPC1除去累積リターンを生成中...")
    detail_path = service.generate_pca_denoised_linechart(
        heatmap_type="detail",
        lookback_days=1095,
        max_assets=None,
        normalize=True,
        show_legend=True,
    )
    if detail_path:
        logger.info(f"✓ Detail PC1除去: {detail_path}")
    else:
        logger.error("✗ Detail PC1除去の生成に失敗しました")


if __name__ == "__main__":
    main()


