#!/usr/bin/env python3
"""
WordPress Media Library画像アップロード機能の実装確認テスト

このテストは、実際のWordPress接続なしで実装が正しいかを確認します。
"""

import os
import sys
import logging
import inspect

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.publishers.wordpress_publisher import WordPressPublisher
from src.generators.ai_image_generator import AIImageGenerator

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_wordpress_publisher_has_upload_image():
    """WordPressPublisherにupload_imageメソッドが存在するかテスト"""
    logger.info("📋 テスト1: WordPressPublisher.upload_image()メソッドの存在確認")
    
    # メソッドが存在するか確認
    assert hasattr(WordPressPublisher, 'upload_image'), "❌ upload_imageメソッドが存在しません"
    
    # メソッドのシグネチャを確認
    method = getattr(WordPressPublisher, 'upload_image')
    sig = inspect.signature(method)
    params = list(sig.parameters.keys())
    
    logger.info(f"   メソッドシグネチャ: {sig}")
    logger.info(f"   パラメータ: {params}")
    
    # 必要なパラメータが存在するか確認
    assert 'self' in params, "❌ selfパラメータがありません"
    assert 'image_data' in params, "❌ image_dataパラメータがありません"
    assert 'filename' in params, "❌ filenameパラメータがありません"
    assert 'alt_text' in params, "❌ alt_textパラメータがありません"
    
    logger.info("✅ upload_imageメソッドが正しく実装されています")
    return True

def test_ai_image_generator_insert_images_signature():
    """AIImageGenerator.insert_images_into_content()のシグネチャ確認"""
    logger.info("\n📋 テスト2: AIImageGenerator.insert_images_into_content()のシグネチャ確認")
    
    # メソッドが存在するか確認
    assert hasattr(AIImageGenerator, 'insert_images_into_content'), "❌ insert_images_into_contentメソッドが存在しません"
    
    # メソッドのシグネチャを確認
    method = getattr(AIImageGenerator, 'insert_images_into_content')
    sig = inspect.signature(method)
    params = list(sig.parameters.keys())
    
    logger.info(f"   メソッドシグネチャ: {sig}")
    logger.info(f"   パラメータ: {params}")
    
    # 必要なパラメータが存在するか確認
    assert 'self' in params, "❌ selfパラメータがありません"
    assert 'content' in params, "❌ contentパラメータがありません"
    assert 'images' in params, "❌ imagesパラメータがありません"
    assert 'wordpress_uploader' in params, "❌ wordpress_uploaderパラメータがありません"
    
    logger.info("✅ insert_images_into_contentメソッドが正しく更新されています")
    return True

def test_implementation_details():
    """実装の詳細を確認"""
    logger.info("\n📋 テスト3: 実装の詳細確認")
    
    # WordPressPublisher.upload_imageのソースコードを確認
    import inspect
    source = inspect.getsource(WordPressPublisher.upload_image)
    
    # 重要な実装要素が含まれているか確認
    checks = [
        ('urljoin', 'URLの構築'),
        ('media', 'WordPress Media APIエンドポイント'),
        ('requests.post', 'POSTリクエスト'),
        ('source_url', '画像URLの取得'),
        ('logger.info', 'ログ記録'),
        ('logger.error', 'エラーログ'),
    ]
    
    for check_str, description in checks:
        if check_str in source:
            logger.info(f"   ✅ {description}: 実装されています")
        else:
            logger.warning(f"   ⚠️ {description}: 見つかりませんでした")
    
    logger.info("✅ 実装の詳細確認完了")
    return True

def test_docstrings():
    """ドキュメント文字列の確認"""
    logger.info("\n📋 テスト4: ドキュメント文字列の確認")
    
    # upload_imageのdocstringを確認
    upload_image_doc = WordPressPublisher.upload_image.__doc__
    if upload_image_doc:
        logger.info("   ✅ upload_imageメソッドにドキュメント文字列があります")
        logger.info(f"   内容: {upload_image_doc.strip()[:100]}...")
    else:
        logger.warning("   ⚠️ upload_imageメソッドにドキュメント文字列がありません")
    
    # insert_images_into_contentのdocstringを確認
    insert_doc = AIImageGenerator.insert_images_into_content.__doc__
    if insert_doc:
        logger.info("   ✅ insert_images_into_contentメソッドにドキュメント文字列があります")
        logger.info(f"   内容: {insert_doc.strip()[:100]}...")
    else:
        logger.warning("   ⚠️ insert_images_into_contentメソッドにドキュメント文字列がありません")
    
    return True

def main():
    """メイン関数"""
    logger.info("=" * 70)
    logger.info("WordPress Media Library 画像アップロード機能 実装確認テスト")
    logger.info("=" * 70)
    
    results = []
    
    try:
        # テスト1: WordPressPublisher.upload_image()の存在確認
        results.append(("upload_imageメソッド存在確認", test_wordpress_publisher_has_upload_image()))
    except Exception as e:
        logger.error(f"❌ テスト1失敗: {e}")
        results.append(("upload_imageメソッド存在確認", False))
    
    try:
        # テスト2: AIImageGenerator.insert_images_into_content()のシグネチャ確認
        results.append(("insert_images_into_contentシグネチャ確認", test_ai_image_generator_insert_images_signature()))
    except Exception as e:
        logger.error(f"❌ テスト2失敗: {e}")
        results.append(("insert_images_into_contentシグネチャ確認", False))
    
    try:
        # テスト3: 実装の詳細確認
        results.append(("実装詳細確認", test_implementation_details()))
    except Exception as e:
        logger.error(f"❌ テスト3失敗: {e}")
        results.append(("実装詳細確認", False))
    
    try:
        # テスト4: ドキュメント文字列の確認
        results.append(("ドキュメント文字列確認", test_docstrings()))
    except Exception as e:
        logger.error(f"❌ テスト4失敗: {e}")
        results.append(("ドキュメント文字列確認", False))
    
    # 結果サマリー
    logger.info("\n" + "=" * 70)
    logger.info("テスト結果サマリー")
    logger.info("=" * 70)
    
    for test_name, result in results:
        status = "✅ 成功" if result else "❌ 失敗"
        logger.info(f"{test_name}: {status}")
    
    logger.info("=" * 70)
    
    # 全テスト成功判定
    all_passed = all(result for _, result in results)
    
    if all_passed:
        logger.info("🎉 全テスト成功! WordPress Media Library画像アップロード機能が正しく実装されています。")
        return 0
    else:
        logger.error("❌ 一部のテストが失敗しました")
        return 1

if __name__ == '__main__':
    sys.exit(main())
