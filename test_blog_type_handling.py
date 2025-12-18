#!/usr/bin/env python3
"""
ブログタイプ別処理のテスト

このテストは、ArticleOptimizerFlowが各ブログタイプを正しく処理できることを確認します。
"""

import os
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent))

from src.flows.article_optimizer_flow import ArticleOptimizerFlow


def test_wordpress_config_loading():
    """WordPress設定の読み込みテスト"""
    print("=" * 80)
    print("WordPress設定読み込みテスト")
    print("=" * 80)
    
    # テスト対象のブログタイプ
    blog_types = ['ai', 'gaming', 'lifestyle', 'rakuten_room']
    
    for blog_type in blog_types:
        print(f"\n📝 ブログタイプ: {blog_type}")
        flow = ArticleOptimizerFlow(blog_type=blog_type)
        config = flow._get_wordpress_config()
        
        if config:
            print(f"   ✅ 設定読み込み成功")
            print(f"   URL: {config.get('url', 'N/A')}")
            print(f"   Username: {config.get('username', 'N/A')}")
            print(f"   Password: {'*' * len(config.get('password', '')) if config.get('password') else 'N/A'}")
        else:
            print(f"   ⚠️ 設定が見つかりません（環境変数が未設定の可能性があります）")


def test_file_saving_blog_types():
    """ファイル保存ブログタイプのテスト"""
    print("\n" + "=" * 80)
    print("ファイル保存ブログタイプテスト")
    print("=" * 80)
    
    # note/premiumはファイル保存のみ
    file_saving_types = ['note', 'premium']
    
    for blog_type in file_saving_types:
        print(f"\n📝 ブログタイプ: {blog_type}")
        flow = ArticleOptimizerFlow(blog_type=blog_type)
        
        # このブログタイプはWordPress設定を持たないはず
        config = flow._get_wordpress_config()
        if config is None:
            print(f"   ✅ 正しくWordPress設定なし（ファイル保存のみ）")
        else:
            print(f"   ⚠️ 予期しないWordPress設定が見つかりました")


def test_default_categories():
    """デフォルトカテゴリーのテスト"""
    print("\n" + "=" * 80)
    print("デフォルトカテゴリーテスト")
    print("=" * 80)
    
    all_blog_types = ['ai', 'gaming', 'lifestyle', 'note', 'rakuten_room', 'premium']
    
    for blog_type in all_blog_types:
        print(f"\n📝 ブログタイプ: {blog_type}")
        flow = ArticleOptimizerFlow(blog_type=blog_type)
        category = flow._get_default_category()
        print(f"   デフォルトカテゴリー: {category}")


def test_blog_type_routing():
    """ブログタイプ別のルーティングテスト"""
    print("\n" + "=" * 80)
    print("ブログタイプ別ルーティングテスト")
    print("=" * 80)
    
    print("\n📌 WordPress投稿ブログタイプ:")
    wordpress_types = ['ai', 'gaming', 'lifestyle', 'rakuten_room']
    for blog_type in wordpress_types:
        flow = ArticleOptimizerFlow(blog_type=blog_type)
        config = flow._get_wordpress_config()
        status = "✅ 設定あり" if config else "⚠️ 設定なし"
        print(f"   {blog_type}: {status}")
    
    print("\n📌 ファイル保存のみブログタイプ:")
    file_types = ['note', 'premium']
    for blog_type in file_types:
        flow = ArticleOptimizerFlow(blog_type=blog_type)
        config = flow._get_wordpress_config()
        status = "✅ 設定なし（正常）" if config is None else "⚠️ 予期しない設定"
        print(f"   {blog_type}: {status}")


def main():
    """メイン関数"""
    print("\n🚀 ブログタイプ別処理テスト開始\n")
    
    try:
        # 各テストを実行
        test_wordpress_config_loading()
        test_file_saving_blog_types()
        test_default_categories()
        test_blog_type_routing()
        
        print("\n" + "=" * 80)
        print("✅ すべてのテストが完了しました")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ テスト中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
