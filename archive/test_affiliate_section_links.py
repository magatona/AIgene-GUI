#!/usr/bin/env python3
"""
アフィリエイトセクションのリンク生成テスト
記事の最後に追加される「関連プロダクトピックアップ」セクションで
Amazonアソシエイトリンクが正しく適用されているかを確認
"""

import os
import sys
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from src.utils.affiliate_helper import (
    select_affiliate_product,
    generate_ai_affiliate_recommendations,
    _build_fallback_section,
    _build_ai_affiliate_section,
    AffiliateSelection,
    AffiliateProduct,
    _build_amazon_link
)

def test_fallback_section_links():
    """フォールバックセクションのリンク生成テスト"""
    print("=" * 60)
    print("テスト1: フォールバックセクションのリンク生成")
    print("=" * 60)
    
    # テスト用の商品を作成
    test_product = AffiliateProduct(
        name="NVIDIA GeForce RTX 4080",
        search_query="NVIDIA RTX 4080",
        blog_types=["ai", "gaming"],
        match_keywords=["rtx 4080", "nvidia"],
        blurb="最新のAI処理に最適な高性能GPU",
        bullets=[
            "AI推論が最大2倍高速化",
            "DLSS 3.5対応",
            "低遅延でのゲーム配信に強い"
        ],
        image_title="NVIDIA RTX 4080",
        image_prompt="high-end GPU"
    )
    
    # Amazonリンクを生成
    amazon_link = _build_amazon_link(test_product.search_query)
    
    # AffiliateSelectionを作成
    selection = AffiliateSelection(
        product=test_product,
        link_url=amazon_link,
        score=100
    )
    
    # フォールバックセクションを生成
    section = _build_fallback_section([selection])
    
    print("\n生成されたセクション:")
    print("-" * 60)
    print(section)
    print("-" * 60)
    
    # リンクが含まれているか確認
    if f"[{test_product.name}の詳細を見る]" in section:
        print("\n✅ 商品名がマークダウンリンク形式になっています")
    else:
        print("\n❌ 商品名がマークダウンリンク形式になっていません")
        return False
    
    if amazon_link in section:
        print(f"✅ Amazonリンクが含まれています: {amazon_link}")
    else:
        print(f"❌ Amazonリンクが含まれていません")
        return False
    
    # アソシエイトタグが含まれているか確認
    partner_tag = os.getenv("AMAZON_PARTNER_TAG", "")
    if partner_tag and f"tag={partner_tag}" in section:
        print(f"✅ アソシエイトタグが含まれています: {partner_tag}")
    else:
        print(f"⚠️ アソシエイトタグが含まれていません（環境変数未設定の可能性）")
    
    return True

def test_ai_affiliate_section_links():
    """AI生成アフィリエイトセクションのリンク生成テスト"""
    print("\n" + "=" * 60)
    print("テスト2: AI生成アフィリエイトセクションのリンク生成")
    print("=" * 60)
    
    # テスト用の商品を作成
    test_products = [
        AffiliateProduct(
            name="Google Pixel 8a",
            search_query="Google Pixel 8a",
            blog_types=["ai"],
            match_keywords=["pixel 8a", "google"],
            blurb="Google AIをポケットに。最も賢いスマートフォン。",
            bullets=[
                "Gemini Nano搭載",
                "ベストテイク機能",
                "高速なAI処理"
            ],
            image_title="Google Pixel 8a",
            image_prompt="smartphone"
        ),
        AffiliateProduct(
            name="Apple Watch SE",
            search_query="Apple Watch SE",
            blog_types=["ai"],
            match_keywords=["apple watch", "watch se"],
            blurb="健康と安全を見守るパートナー",
            bullets=[
                "衝突事故検出",
                "心拍数の通知",
                "インターネット接続"
            ],
            image_title="Apple Watch SE",
            image_prompt="smartwatch"
        )
    ]
    
    # AffiliateSelectionリストを作成
    selections = []
    for product in test_products:
        amazon_link = _build_amazon_link(product.search_query)
        selection = AffiliateSelection(
            product=product,
            link_url=amazon_link,
            score=100
        )
        selections.append(selection)
    
    # AI生成アフィリエイトセクションを生成
    section = _build_ai_affiliate_section(selections)
    
    print("\n生成されたセクション:")
    print("-" * 60)
    print(section)
    print("-" * 60)
    
    # 各商品のリンクが含まれているか確認
    all_links_ok = True
    for selection in selections:
        product_name = selection.product.name
        amazon_link = selection.link_url
        
        if f"[{product_name}の詳細を見る]" in section:
            print(f"\n✅ {product_name}: マークダウンリンク形式OK")
        else:
            print(f"\n❌ {product_name}: マークダウンリンク形式NG")
            all_links_ok = False
        
        if amazon_link in section:
            print(f"✅ {product_name}: Amazonリンク含まれています")
        else:
            print(f"❌ {product_name}: Amazonリンク含まれていません")
            all_links_ok = False
    
    return all_links_ok

def test_real_affiliate_recommendation():
    """実際のアフィリエイト推薦機能のテスト"""
    print("\n" + "=" * 60)
    print("テスト3: 実際のアフィリエイト推薦機能")
    print("=" * 60)
    
    # テスト用の記事
    test_article_title = "2025年のAI技術トレンド"
    test_article_body = """
    # 2025年のAI技術トレンド
    
    ## はじめに
    2025年、AI技術は新たな段階に入りました。特にNVIDIA GeForce RTX 4080のような
    高性能GPUの登場により、個人でも高度なAI処理が可能になっています。
    
    ## 主要なトレンド
    1. 生成AI技術の進化
    2. エッジAIの普及
    3. AI倫理の重要性
    
    ## まとめ
    これからのAI時代に備えて、適切なハードウェアとソフトウェアの選択が重要です。
    """
    
    # アフィリエイト推薦を実行
    print("\n既存商品カタログからの推薦をテスト中...")
    recommendation = select_affiliate_product(
        article_title=test_article_title,
        article_body=test_article_body,
        blog_type="ai",
        context_text="",
        top_n=3
    )
    
    if recommendation:
        print(f"\n推薦された商品数: {len(recommendation.selections)}")
        print(f"AI生成: {recommendation.ai_generated}")
        
        print("\n生成されたアフィリエイトセクション:")
        print("-" * 60)
        print(recommendation.section_markdown[:500] + "..." if len(recommendation.section_markdown) > 500 else recommendation.section_markdown)
        print("-" * 60)
        
        # リンクが含まれているか確認
        has_markdown_links = "[" in recommendation.section_markdown and "](" in recommendation.section_markdown
        has_amazon_links = "amazon.co.jp" in recommendation.section_markdown
        
        if has_markdown_links:
            print("\n✅ マークダウンリンク形式が含まれています")
        else:
            print("\n❌ マークダウンリンク形式が含まれていません")
        
        if has_amazon_links:
            print("✅ Amazonリンクが含まれています")
        else:
            print("❌ Amazonリンクが含まれていません")
        
        return has_markdown_links and has_amazon_links
    else:
        print("\n❌ アフィリエイト推薦が失敗しました")
        return False

def main():
    """メインテスト実行"""
    print("\n🔍 アフィリエイトセクションのリンク生成テスト開始\n")
    
    results = []
    
    # テスト1: フォールバックセクション
    try:
        result1 = test_fallback_section_links()
        results.append(("フォールバックセクション", result1))
    except Exception as e:
        print(f"\n❌ テスト1でエラー: {e}")
        results.append(("フォールバックセクション", False))
    
    # テスト2: AI生成セクション
    try:
        result2 = test_ai_affiliate_section_links()
        results.append(("AI生成セクション", result2))
    except Exception as e:
        print(f"\n❌ テスト2でエラー: {e}")
        results.append(("AI生成セクション", False))
    
    # テスト3: 実際の推薦機能
    try:
        result3 = test_real_affiliate_recommendation()
        results.append(("実際の推薦機能", result3))
    except Exception as e:
        print(f"\n❌ テスト3でエラー: {e}")
        results.append(("実際の推薦機能", False))
    
    # 結果サマリー
    print("\n" + "=" * 60)
    print("テスト結果サマリー")
    print("=" * 60)
    
    for test_name, result in results:
        status = "✅ 成功" if result else "❌ 失敗"
        print(f"{test_name}: {status}")
    
    all_passed = all(result for _, result in results)
    
    if all_passed:
        print("\n🎉 全てのテストが成功しました！")
        print("記事の最後のアフィリエイトセクションでリンクが正しく機能します。")
    else:
        print("\n⚠️ 一部のテストが失敗しました。")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
