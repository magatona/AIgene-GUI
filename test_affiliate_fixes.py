#!/usr/bin/env python3
"""
アフィリエイト修正のテスト

修正した機能をテストします：
1. フォールバック文中アフィリエイト
2. フォールバック文末アフィリエイト
3. 記事途切れ修正
"""

import os
import sys
import logging
from dotenv import load_dotenv

# パスを追加
sys.path.append('.')

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_affiliate_fixes():
    """アフィリエイト修正のテスト"""
    print("🧪 アフィリエイト修正テスト開始")
    
    try:
        from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
        
        # フローを初期化
        flow = MultiSourceWordPressFlow(provider="claude4", blog_type="ai")
        
        # テスト用の記事コンテンツ（途切れている）
        test_content = """# AIが変える2025年のビジネス戦略

## はじめに

2025年、AI技術はビジネスの根幹を変えようとしています。

## AI技術の最新動向

最新のAI技術について詳しく見ていきましょう。

### 生成AI技術の進化

生成AI技術は2025年に入ってさらなる進化を遂げています。

## ビジネスへの実践的活用

AIをビジネスに活用する際の重要なポイントを見ていきましょう。

### カスタマーサービスの革新

AIチャットボットの進化により、24時間365日の高品質なカスタマーサポートが実現できます。

## 導入時の注意点

AI導入時には以下のセキュリティ対策が重要です。

### セキュリティ対策

データの暗号化やアクセス権限の管理が重要です"""
        
        test_title = "AIが変える2025年のビジネス戦略"
        
        print(f"\n📝 元の記事: {len(test_content)}文字")
        
        # 1. 文中アフィリエイトのフォールバックテスト
        print("\n🔗 文中アフィリエイト（フォールバック）テスト")
        mid_content = flow._insert_fallback_mid_affiliate(test_content, test_title)
        print(f"文中アフィリエイト後: {len(mid_content)}文字")
        
        # 2. 文末アフィリエイトのフォールバックテスト
        print("\n📤 文末アフィリエイト（フォールバック）テスト")
        end_content = flow._generate_fallback_affiliate_section(test_title, mid_content)
        print(f"文末アフィリエイト後: {len(end_content)}文字")
        
        # 3. 記事途切れ修正テスト
        print("\n✂️ 記事途切れ修正テスト")
        final_content = flow._fix_content_truncation(end_content, test_title)
        print(f"最終的な文字数: {len(final_content)}文字")
        
        # 結果の確認
        print("\n📊 修正結果の確認")
        
        # 文中アフィリエイトがあるかチェック
        has_mid_affiliate = "💡 おすすめの関連ツール・商品" in final_content
        print(f"文中アフィリエイト: {'✅' if has_mid_affiliate else '❌'}")
        
        # 文末アフィリエイトがあるかチェック
        has_end_affiliate = "関連プロダクトピックアップ" in final_content
        print(f"文末アフィリエイト: {'✅' if has_end_affiliate else '❌'}")
        
        # まとめセクションがあるかチェック
        has_summary = "## まとめ" in final_content
        print(f"まとめセクション: {'✅' if has_summary else '❌'}")
        
        # Amazonリンクがあるかチェック
        has_amazon_links = "amazon.co.jp" in final_content
        print(f"Amazonリンク: {'✅' if has_amazon_links else '❌'}")
        
        # 最後の500文字を表示
        print("\n📄 修正後の記事（最後の500文字）:")
        print("=" * 50)
        print(final_content[-500:])
        print("=" * 50)
        
        print("\n✅ アフィリエイト修正テスト完了")
        
        return final_content
        
    except Exception as e:
        print(f"❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    test_affiliate_fixes()