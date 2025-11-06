"""
相関ヒートマップ生成テストスクリプト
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

    # Overview 相関ヒートマップ
    logger.info("Overviewの相関ヒートマップを生成中...")
    overview_path = service.generate_correlation_heatmap(
        heatmap_type="overview",
        lookback_days=1095,
        method='pearson',
        min_periods=60,
        annot=False
    )
    if overview_path:
        logger.info(f"✓ Overview相関ヒートマップ: {overview_path}")
    else:
        logger.error("✗ Overview相関ヒートマップの生成に失敗しました")

    # Detail 相関ヒートマップ
    logger.info("Detailの相関ヒートマップを生成中...")
    detail_path = service.generate_correlation_heatmap(
        heatmap_type="detail",
        lookback_days=1095,
        method='pearson',
        min_periods=60,
        annot=False
    )
    if detail_path:
        logger.info(f"✓ Detail相関ヒートマップ: {detail_path}")
    else:
        logger.error("✗ Detail相関ヒートマップの生成に失敗しました")


if __name__ == "__main__":
    main()


