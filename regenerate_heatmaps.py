"""
ヒートマップを再生成するスクリプト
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
    logger.info("ヒートマップの再生成を開始します...")
    
    heatmap_service = HeatmapService()
    
    # Overviewヒートマップを生成
    logger.info("Overviewヒートマップを生成中...")
    overview_files = heatmap_service.generate_overview_heatmaps()
    logger.info(f"Overviewヒートマップ生成完了: {len(overview_files)}個のファイル")
    for period, path in overview_files.items():
        logger.info(f"  - {period}: {path}")
    
    # Detailヒートマップを生成
    logger.info("Detailヒートマップを生成中...")
    detail_files = heatmap_service.generate_detail_heatmaps()
    logger.info(f"Detailヒートマップ生成完了: {len(detail_files)}個のファイル")
    for period, path in detail_files.items():
        logger.info(f"  - {period}: {path}")
    
    logger.info("全てのヒートマップの再生成が完了しました！")


if __name__ == "__main__":
    main()

