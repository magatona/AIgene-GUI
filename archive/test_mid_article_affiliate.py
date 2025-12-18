#!/usr/bin/env python3
"""
途中アフィリエイト挿入機能のテスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_mid_article_affiliate():
    """途中アフィリエイト挿入機能のテスト"""
    print("=== 途中アフィリエイト挿入機能テスト ===\n")
    
    # テスト用記事
    test_article = """# AIツールの完全活用ガイド

## はじめに

AIツールは現代のビジネスに欠かせない存在となっています。本記事では、AIツールの基本から実践的な活用方法まで詳しく解説します。

## AIツールとは

AIツールとは、人工知能技術を活用したソフトウェアやサービスの総称です。

## 基本的な使い方

AIツールを使い始めるには、まず適切なツールを選択することが重要です。

### アカウント作成

多くのAIツールは無料プランを提供しています。

### 初期設定

使用目的に応じて設定をカスタマイズしましょう。

## 実践的な活用方法

ここでは具体的な活用シーンを紹介します。

### ビジネス文書作成

AIツールを使えば、報告書やプレゼン資料を効率的に作成できます。

### コード生成

プログラミング作業も大幅に効率化できます。

## 応用テクニック

さらに高度な使い方を学びましょう。

## まとめ

AIツールを適切に活用することで、業務効率を大幅に向上させることができます。
"""
    
    try:
        from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
        
        print("フローを初期化中...")
        flow = MultiSourceWordPressFlow(provider="gemini", blog_type="ai")
        
        print("途中アフィリエイト挿入位置を検出中...")
        position = flow._find_optimal_mid_position(test_article)
        lines = test_article.split('\n')
        print(f"✅ 挿入位置: {position}行目")
        print(f"   挿入位置の見出し: {lines[position] if position < len(lines) else '(記事末尾)'}")
        
        print("\n途中アフィリエイトセクションを生成中...")
        # モックの商品データ
        from src.utils.affiliate_helper import AffiliateProduct, AffiliateSelection
        
        mock_products = [
            AffiliateSelection(
                product=AffiliateProduct(
                    name="ChatGPT Plus",
                    search_query="ChatGPT Plus",
                    blog_types=["ai"],
                    match_keywords=["chatgpt", "gpt"],
                    blurb="最も人気のある対話型AIツール。高度な推論能力と創造性を兼ね備えています。",
                    bullets=[
                        "GPT-4による高品質な応答",
                        "画像生成・分析機能",
                        "プラグインによる拡張性"
                    ],
                    image_title="ChatGPT Plus",
                    image_prompt="ChatGPT interface"
                ),
                link_url="https://www.amazon.co.jp/s?k=ChatGPT+Plus&tag=test-22",
                score=100
            ),
            AffiliateSelection(
                product=AffiliateProduct(
                    name="Claude Pro",
                    search_query="Claude Pro",
                    blog_types=["ai"],
                    match_keywords=["claude"],
                    blurb="長文処理に優れたAIアシスタント。コード生成や文書作成に最適。",
                    bullets=[
                        "200K tokensの長文対応",
                        "高度なコード生成能力",
                        "安全性重視の設計"
                    ],
                    image_title="Claude Pro",
                    image_prompt="Claude interface"
                ),
                link_url="https://www.amazon.co.jp/s?k=Claude+Pro&tag=test-22",
                score=95
            )
        ]
        
        mid_section = flow._create_decorated_mid_affiliate_section(
            mock_products,
            "AIツールの完全活用ガイド"
        )
        
        print("\n【生成された途中アフィリエイトセクション】")
        print(mid_section)
        
        print("\n記事に挿入中...")
        enhanced_article = flow._insert_at_position(test_article, mid_section, position)
        
        print("\n✅ 挿入完了！")
        print("\n【拡張された記事（一部）】")
        print(enhanced_article[:2000] + "..." if len(enhanced_article) > 2000 else enhanced_article)
        
    except ImportError as e:
        print(f"❌ インポートエラー: {e}")
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_mid_article_affiliate()