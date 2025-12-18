#!/usr/bin/env python3
"""
WordPress Media Library画像アップロード機能のテスト

このテストは、WordPressPublisher.upload_image()メソッドが正しく実装されているかを確認します。
"""

import os
import sys
import logging
from io import BytesIO
from PIL import Image

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.publishers.wordpress_publisher import WordPressPublisher, WordPressConfig
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def create_test_image() -> bytes:
    """テスト用の画像を生成"""
    # 100x100のテスト画像を作成
    img = Image.new('RGB', (100, 100), color='blue')
    
    # バイトデータに変換
    img_bytes = BytesIO()
    img.save(img_bytes, format='PNG')
    img_bytes.seek(0)
    
    return img_bytes.read()

def test_upload_image():
    """画像アップロード機能のテスト"""
    try:
        logger.info("🧪 WordPress画像アップロード機能のテスト開始")
        
        # WordPressPublisherを初期化
        config = WordPressConfig(
            url=os.getenv('WORDPRESS_URL') or os.getenv('WP_URL'),
            username=os.getenv('WORDPRESS_USERNAME') or os.getenv('WP_USERNAME'),
            password=os.getenv('WORDPRESS_APP_PASSWORD') or os.getenv('WP_PASSWORD'),
            blog_type='ai'
        )
        
        publisher = WordPressPublisher(config)
        logger.info("✅ WordPressPublisher初期化成功")
        
        # テスト画像を生成
        test_image_data = create_test_image()
        logger.info("✅ テスト画像生成成功")
        
        # 画像をアップロード
        filename = f"test_image_{os.getpid()}.png"
        alt_text = "テスト画像 - WordPress Media Library アップロード機能のテスト"
        
        logger.info(f"📤 画像アップロード中: {filename}")
        uploaded_url = publisher.upload_image(test_image_data, filename, alt_text)
        
        if uploaded_url:
            logger.info(f"✅ 画像アップロード成功!")
            logger.info(f"   - ファイル名: {filename}")
            logger.info(f"   - URL: {uploaded_url}")
            logger.info(f"   - 代替テキスト: {alt_text}")
            return True
        else:
            logger.error("❌ 画像アップロード失敗")
            return False
            
    except Exception as e:
        logger.error(f"❌ テスト実行エラー: {e}", exc_info=True)
        return False

def test_upload_image_method_exists():
    """upload_imageメソッドが存在するかテスト"""
    try:
        config = WordPressConfig(
            url=os.getenv('WORDPRESS_URL') or os.getenv('WP_URL'),
            username=os.getenv('WORDPRESS_USERNAME') or os.getenv('WP_USERNAME'),
            password=os.getenv('WORDPRESS_APP_PASSWORD') or os.getenv('WP_PASSWORD'),
            blog_type='ai'
        )
        
        publisher = WordPressPublisher(config)
        
        # メソッドが存在するか確認
        assert hasattr(publisher, 'upload_image'), "upload_imageメソッドが存在しません"
        assert callable(publisher.upload_image), "upload_imageメソッドが呼び出し可能ではありません"
        
        logger.info("✅ upload_imageメソッドが正しく実装されています")
        return True
        
    except Exception as e:
        logger.error(f"❌ メソッド存在確認エラー: {e}")
        return False

def main():
    """メイン関数"""
    logger.info("=" * 60)
    logger.info("WordPress Media Library 画像アップロード機能テスト")
    logger.info("=" * 60)
    
    # テスト1: メソッドの存在確認
    logger.info("\n📋 テスト1: upload_imageメソッドの存在確認")
    test1_result = test_upload_image_method_exists()
    
    # テスト2: 実際の画像アップロード（WordPress接続が必要）
    logger.info("\n📋 テスト2: 実際の画像アップロード")
    logger.info("⚠️ このテストはWordPress接続が必要です")
    
    # WordPress設定が存在するか確認
    wp_url = os.getenv('WORDPRESS_URL') or os.getenv('WP_URL')
    if not wp_url:
        logger.warning("⚠️ WordPress設定が見つかりません。テスト2をスキップします。")
        test2_result = None
    else:
        test2_result = test_upload_image()
    
    # 結果サマリー
    logger.info("\n" + "=" * 60)
    logger.info("テスト結果サマリー")
    logger.info("=" * 60)
    logger.info(f"テスト1 (メソッド存在確認): {'✅ 成功' if test1_result else '❌ 失敗'}")
    
    if test2_result is not None:
        logger.info(f"テスト2 (画像アップロード): {'✅ 成功' if test2_result else '❌ 失敗'}")
    else:
        logger.info("テスト2 (画像アップロード): ⚠️ スキップ")
    
    logger.info("=" * 60)
    
    # 全テスト成功判定
    if test1_result and (test2_result is None or test2_result):
        logger.info("🎉 全テスト成功!")
        return 0
    else:
        logger.error("❌ 一部のテストが失敗しました")
        return 1

if __name__ == '__main__':
    sys.exit(main())
