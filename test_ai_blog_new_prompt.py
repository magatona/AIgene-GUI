#!/usr/bin/env python3
"""
新しいAIブログプロンプトのテスト

テーマ: AIアシスタント紹介
"""

import os
import sys
import logging

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """新しいプロンプトでAIブログ記事を生成"""
    
    # 環境変数を設定
    os.environ['ENABLE_DISCLAIMER_LINK'] = 'false'  # 免責事項を無効化
    os.environ['ENABLE_MID_ARTICLE_AFFILIATE'] = 'false'  # 途中アフィリエイトを無効化
    os.environ['ENABLE_END_ARTICLE_AFFILIATE'] = 'true'  # 末尾アフィリエイトは有効
    os.environ['ENABLE_IMAGE_GENERATION'] = 'true'  # 画像生成を有効化
    os.environ['ENABLE_GOOGLE_SEARCH'] = 'true'  # Google検索を有効化
    os.environ['ENABLE_SOCIAL_BOOST'] = 'true'  # SNS投稿文を生成
    
    logger.info("=" * 80)
    logger.info("🤖 新しいAIブログプロンプトのテスト")
    logger.info("=" * 80)
    logger.info("テーマ: AIアシスタント紹介")
    logger.info("ブログタイプ: ai")
    logger.info("プロバイダー: gemini (Gemini 3 Pro Preview)")
    logger.info("画像生成: 有効")
    logger.info("SNS投稿文: 有効")
    logger.info("=" * 80)
    
    # フローを初期化
    flow = MultiSourceWordPressFlow(provider="gemini", blog_type="ai")
    
    # カスタムトピック
    custom_topic = "【2025年最新】AIアシスタント徹底比較｜ChatGPT・Claude・Geminiの選び方完全ガイド"
    
    logger.info("🚀 記事生成開始...")
    
    try:
        # 記事を生成・投稿
        result = flow.run_auto_flow(custom_topic=custom_topic)
        
        if result:
            logger.info("✅ 記事生成成功")
            logger.info("=" * 80)
            logger.info("✨ テスト完了")
            logger.info("=" * 80)
        else:
            logger.error("❌ 記事生成失敗")
    
    except Exception as e:
        logger.error(f"❌ エラー発生: {e}", exc_info=True)

if __name__ == "__main__":
    main()
