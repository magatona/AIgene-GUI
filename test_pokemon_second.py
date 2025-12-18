#!/usr/bin/env python3
"""
ポケモンクロスオーバー記事 - 2記事目テスト生成

使用方法:
    python test_pokemon_second.py
"""

import os
import sys
import logging

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
from dotenv import load_dotenv

load_dotenv()

# ロガー設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def main():
    """メイン処理"""
    logger.info("=" * 80)
    logger.info("🎮 ポケモンクロスオーバー記事 - 2記事目テスト生成")
    logger.info("=" * 80)
    
    # 途中アフィリエイトを無効化
    os.environ['ENABLE_MID_ARTICLE_AFFILIATE'] = 'false'
    logger.info("⚠️ 途中アフィリエイト: 無効")
    
    # タイトルに【IF考察】を追加
    os.environ['ENABLE_IF_TITLE_PREFIX'] = 'true'
    logger.info("✅ タイトルプレフィックス: 【IF考察】")
    
    # テスト用トピック（2つ目）
    test_topic = "【科学が生んだ悲劇】ミュウツー VS セフィロス - 遺伝子操作とジェノバ細胞、存在意義をかけた哲学的バトル"
    
    logger.info(f"📝 テストトピック: {test_topic}")
    logger.info(f"🎮 投稿先: ゲームブログ")
    logger.info(f"🤖 モデル: Gemini 3 Pro Preview")
    logger.info(f"🎨 画像品質: 高品質モード")
    logger.info("=" * 80)
    
    try:
        # MultiSourceWordPressFlowを使用
        flow = MultiSourceWordPressFlow(
            provider="gemini",
            blog_type="gaming"
        )
        
        # 記事生成実行
        logger.info("🚀 記事生成開始...")
        success = flow.run_auto_flow(custom_topic=test_topic)
        
        if success:
            logger.info("")
            logger.info("=" * 80)
            logger.info("✅ テスト記事生成成功！")
            logger.info("=" * 80)
            logger.info("📊 生成内容:")
            logger.info("  - タイトル: 【IF考察】付き")
            logger.info("  - AI画像: 3枚生成（高品質）")
            logger.info("  - アイキャッチ画像: 自動設定")
            logger.info("  - 途中アフィリエイト: 無効")
            logger.info("  - 末尾アフィリエイト: 有効")
            logger.info("  - WordPress投稿: 完了（draft）")
            logger.info("=" * 80)
            return True
        else:
            logger.error("")
            logger.error("=" * 80)
            logger.error("❌ テスト記事生成失敗")
            logger.error("=" * 80)
            return False
            
    except Exception as e:
        logger.error(f"❌ エラー発生: {e}", exc_info=True)
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
