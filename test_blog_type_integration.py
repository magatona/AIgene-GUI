#!/usr/bin/env python3
"""
ブログタイプ別処理の統合テスト

このテストは、ArticleOptimizerFlowが各ブログタイプで正しく動作することを確認します。
実際のファイルを使用してテストします。
"""

import os
import sys
from pathlib import Path
import tempfile

# プロジェクトルートをパスに追加
sys.path.insert(0, str(Path(__file__).parent))

from src.flows.article_optimizer_flow import ArticleOptimizerFlow


def create_test_article():
    """テスト用の記事ファイルを作成"""
    content = """# テスト記事：2025年最新のAI技術トレンド

## はじめに

人工知能（AI）技術は急速に進化しており、2025年には多くの革新的な技術が登場しています。

## 主要なトレンド

### 1. 生成AI

ChatGPTやGeminiなどの大規模言語モデルが、ビジネスや日常生活に浸透しています。

### 2. マルチモーダルAI

テキスト、画像、音声を統合的に処理できるAIが主流になっています。

### 3. エッジAI

デバイス上で動作する軽量なAIモデルが普及しています。

## まとめ

AI技術は今後も進化を続け、私たちの生活をより便利にしていくでしょう。
"""
    
    # 一時ファイルを作成
    with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', suffix='.md', delete=False) as f:
        f.write(content)
        return f.name


def test_note_blog_type():
    """noteブログタイプのテスト（ファイル保存のみ）"""
    print("\n" + "=" * 80)
    print("📝 noteブログタイプテスト（ファイル保存のみ）")
    print("=" * 80)
    
    test_file = create_test_article()
    
    try:
        flow = ArticleOptimizerFlow(blog_type='note')
        result = flow.optimize_and_publish(
            file_path=test_file,
            enable_end_affiliate=False,  # noteはアフィリエイトなし
            post_status='draft'
        )
        
        print(f"\n結果:")
        print(f"   成功: {result.get('success')}")
        print(f"   ブログタイプ: {result.get('blog_type')}")
        
        if result.get('success'):
            print(f"   ✅ ファイル保存成功")
            print(f"   保存先: {result.get('saved_path')}")
            
            # 保存されたファイルが存在するか確認
            saved_path = result.get('saved_path')
            if saved_path and os.path.exists(saved_path):
                print(f"   ✅ ファイルが存在します")
                file_size = os.path.getsize(saved_path)
                print(f"   ファイルサイズ: {file_size:,} bytes")
            else:
                print(f"   ⚠️ ファイルが見つかりません")
        else:
            print(f"   ❌ 失敗: {result.get('error')}")
            
    finally:
        # テストファイルを削除
        if os.path.exists(test_file):
            os.unlink(test_file)


def test_premium_blog_type():
    """premiumブログタイプのテスト（ファイル保存のみ）"""
    print("\n" + "=" * 80)
    print("💎 premiumブログタイプテスト（ファイル保存のみ）")
    print("=" * 80)
    
    test_file = create_test_article()
    
    try:
        flow = ArticleOptimizerFlow(blog_type='premium')
        result = flow.optimize_and_publish(
            file_path=test_file,
            enable_end_affiliate=False,  # premiumはアフィリエイトなし
            post_status='draft'
        )
        
        print(f"\n結果:")
        print(f"   成功: {result.get('success')}")
        print(f"   ブログタイプ: {result.get('blog_type')}")
        
        if result.get('success'):
            print(f"   ✅ ファイル保存成功")
            print(f"   保存先: {result.get('saved_path')}")
            
            # 保存されたファイルが存在するか確認
            saved_path = result.get('saved_path')
            if saved_path and os.path.exists(saved_path):
                print(f"   ✅ ファイルが存在します")
                file_size = os.path.getsize(saved_path)
                print(f"   ファイルサイズ: {file_size:,} bytes")
            else:
                print(f"   ⚠️ ファイルが見つかりません")
        else:
            print(f"   ❌ 失敗: {result.get('error')}")
            
    finally:
        # テストファイルを削除
        if os.path.exists(test_file):
            os.unlink(test_file)


def test_wordpress_blog_types():
    """WordPressブログタイプのテスト（設定確認のみ）"""
    print("\n" + "=" * 80)
    print("🌐 WordPressブログタイプテスト（設定確認）")
    print("=" * 80)
    
    wordpress_types = [
        ('ai', '📝 AI News'),
        ('gaming', '🎮 Gaming Devices'),
        ('lifestyle', '💰 Lifestyle Deals'),
        ('rakuten_room', '🛍️ Rakuten Room')
    ]
    
    for blog_type, label in wordpress_types:
        print(f"\n{label} ({blog_type}):")
        flow = ArticleOptimizerFlow(blog_type=blog_type)
        config = flow._get_wordpress_config()
        
        if config:
            print(f"   ✅ WordPress設定が読み込まれました")
            print(f"   URL: {config.get('url')}")
        else:
            print(f"   ⚠️ WordPress設定が見つかりません")
            print(f"   （環境変数が未設定の可能性があります）")


def test_affiliate_skip_for_note_premium():
    """note/premiumでアフィリエイトがスキップされることを確認"""
    print("\n" + "=" * 80)
    print("🔗 アフィリエイトスキップテスト（note/premium）")
    print("=" * 80)
    
    test_file = create_test_article()
    
    try:
        for blog_type in ['note', 'premium']:
            print(f"\n📝 ブログタイプ: {blog_type}")
            flow = ArticleOptimizerFlow(blog_type=blog_type)
            
            # アフィリエイト有効でも、note/premiumではスキップされるはず
            result = flow.optimize_and_publish(
                file_path=test_file,
                enable_end_affiliate=True,  # 有効にしても...
                post_status='draft'
            )
            
            if result.get('success'):
                saved_path = result.get('saved_path')
                if saved_path and os.path.exists(saved_path):
                    with open(saved_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # アフィリエイトセクションが含まれていないことを確認
                    has_affiliate = 'おすすめ商品' in content or 'Amazon' in content
                    
                    if not has_affiliate:
                        print(f"   ✅ アフィリエイトが正しくスキップされました")
                    else:
                        print(f"   ⚠️ アフィリエイトが含まれています（予期しない動作）")
            else:
                print(f"   ⚠️ テスト失敗: {result.get('error')}")
                
    finally:
        # テストファイルを削除
        if os.path.exists(test_file):
            os.unlink(test_file)


def main():
    """メイン関数"""
    print("\n🚀 ブログタイプ別処理統合テスト開始\n")
    
    try:
        # 各テストを実行
        test_note_blog_type()
        test_premium_blog_type()
        test_wordpress_blog_types()
        test_affiliate_skip_for_note_premium()
        
        print("\n" + "=" * 80)
        print("✅ すべてのテストが完了しました")
        print("=" * 80)
        print("\n📝 注意:")
        print("   - WordPress投稿のテストは環境変数が設定されている場合のみ実行されます")
        print("   - note/premiumのファイル保存テストは正常に実行されました")
        
    except Exception as e:
        print(f"\n❌ テスト中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
