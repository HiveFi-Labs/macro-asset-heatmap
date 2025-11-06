"""
折れ線グラフ生成をテストするスクリプト
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.heatmap_service import HeatmapService
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def main():
    """メイン関数"""
    heatmap_service = HeatmapService()
    
    # Overviewの折れ線グラフを生成
    logger.info("Overviewの日次折れ線グラフを生成中...")
    overview_path = heatmap_service.generate_daily_linechart(
        heatmap_type="overview",
        max_assets=20,  # 最大20資産
        normalize=False,
        show_legend=True
    )
    
    if overview_path:
        logger.info(f"✓ Overviewの折れ線グラフを生成: {overview_path}")
    else:
        logger.error("✗ Overviewの折れ線グラフの生成に失敗しました")
    
    # Detailの折れ線グラフを生成
    logger.info("Detailの日次折れ線グラフを生成中...")
    detail_path = heatmap_service.generate_daily_linechart(
        heatmap_type="detail",
        max_assets=30,  # 最大30資産
        normalize=False,
        show_legend=True
    )
    
    if detail_path:
        logger.info(f"✓ Detailの折れ線グラフを生成: {detail_path}")
    else:
        logger.error("✗ Detailの折れ線グラフの生成に失敗しました")

if __name__ == "__main__":
    main()

