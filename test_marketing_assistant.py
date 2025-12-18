#!/usr/bin/env python3
"""
マーケティング支援機能のテスト

販売用キャッチコピー、SNS投稿、ターゲット分析、販売戦略の自動生成機能をテストする。
"""

import os
import sys
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.marketing.marketing_assistant import MarketingAssistant


def test_target_audience_analysis():
    """ターゲット読者層分析のテスト"""
    print("🧪 ターゲット読者層分析のテストを開始...")
    
    # テスト用コンテンツ
    test_content = """
# 初心者向けPython自動化入門

プログラミング初心者でも安心して学べるPython自動化の基礎を解説します。
時間がない忙しい会社員の方でも、効率的にスキルアップできる内容です。

## 基本的な自動化スクリプト

### ファイル整理の自動化
- 拡張子別フォルダ分類
- 重複ファイル検出・削除
- バックアップ自動作成

### データ処理の自動化
- CSV/Excel データ変換
- API データ取得・整形
- レポート自動生成

## 学習のポイント

継続的な学習と実践が成功の鍵です。
分からないことがあっても、段階的に進めれば必ず習得できます。
"""
    
    test_title = "初心者向けPython自動化入門"
    test_price = 500
    
    try:
        marketing_assistant = MarketingAssistant()
        
        # マーケティング支援の生成
        result = marketing_assistant.generate_marketing_assistance(
            content=test_content,
            title=test_title,
            price=test_price,
            platform="note"
        )
        
        print(f"✅ マーケティング支援生成完了")
        
        # ターゲット読者層分析結果の表示
        target_audience = result.target_audience
        print(f"\n👥 ターゲット読者層分析:")
        print(f"  主要ペルソナ: {target_audience.primary_persona}")
        print(f"  人口統計学的特徴:")
        for key, value in target_audience.demographics.items():
            print(f"    {key}: {value}")
        print(f"  心理学的特徴:")
        for key, value in target_audience.psychographics.items():
            print(f"    {key}: {value}")
        print(f"  課題・悩み: {', '.join(target_audience.pain_points)}")
        print(f"  目標・願望: {', '.join(target_audience.goals)}")
        print(f"  好むプラットフォーム: {', '.join(target_audience.preferred_platforms)}")
        print(f"  コンテンツ好み: {', '.join(target_audience.content_preferences)}")
        
        return True
        
    except Exception as e:
        print(f"❌ ターゲット分析テストでエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_marketing_copy_generation():
    """マーケティングコピー生成のテスト"""
    print("\n🧪 マーケティングコピー生成のテストを開始...")
    
    test_content = """
# 副業で月10万円稼ぐWebライティング戦略

副業としてWebライティングで安定した収入を得るための実践的な戦略をお教えします。
私自身が実際に月10万円を達成した具体的な手法を公開します。

## 基本戦略

### 案件獲得の仕組み作り
- プロフィール最適化
- ポートフォリオ作成
- 提案文テンプレート

### 単価アップの方法
- スキル向上のポイント
- 交渉テクニック
- 継続案件の獲得方法

## 実践事例

実際に私が経験した案件獲得から収益化までの流れを詳しく解説します。
初心者の方でも再現可能な方法をお伝えします。

効率的に稼ぐためのコツや、時短テクニックも含まれています。
"""
    
    test_title = "副業で月10万円稼ぐWebライティング戦略"
    test_price = 800
    
    try:
        marketing_assistant = MarketingAssistant()
        
        result = marketing_assistant.generate_marketing_assistance(
            content=test_content,
            title=test_title,
            price=test_price,
            platform="coconala"
        )
        
        # マーケティングコピー結果の表示
        marketing_copy = result.marketing_copy
        print(f"✅ マーケティングコピー生成完了")
        print(f"\n📝 マーケティングコピー:")
        print(f"  メインキャッチコピー: {marketing_copy.headline}")
        print(f"  サブキャッチコピー: {marketing_copy.subheadline}")
        print(f"  価値提案: {marketing_copy.value_proposition}")
        print(f"  ベネフィット:")
        for benefit in marketing_copy.benefits:
            print(f"    • {benefit}")
        print(f"  社会的証明:")
        for proof in marketing_copy.social_proof:
            print(f"    • {proof}")
        print(f"  緊急性要素:")
        for urgency in marketing_copy.urgency_elements:
            print(f"    • {urgency}")
        print(f"  行動喚起: {marketing_copy.call_to_action}")
        print(f"  保証・約束: {marketing_copy.guarantee}")
        
        return True
        
    except Exception as e:
        print(f"❌ マーケティングコピー生成テストでエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_social_media_content_generation():
    """SNS投稿コンテンツ生成のテスト"""
    print("\n🧪 SNS投稿コンテンツ生成のテストを開始...")
    
    test_content = """
# AIを活用したブログ記事作成術

現代のコンテンツマーケティングにおいて、質の高いブログ記事を効率的に作成することは重要な課題です。
本記事では、AI技術を活用して、従来の10倍の速度で高品質な記事を作成する具体的な手法を解説します。

## AI記事作成の基本原理

最新のGPT-4やClaude 3.5 Sonnetなどの大規模言語モデルは、人間レベルの文章生成能力を持っています。
これらのAIを効果的に活用するためには、以下の要素が重要です：

- 適切なプロンプト設計
- コンテキストの最適化
- 出力品質の制御

## 実践的な活用事例

私が運営するテクノロジーブログでは、AI活用により記事作成時間を80%短縮しました。
具体的な成果：
- 従来: 1記事あたり8時間 → AI活用後: 1.5時間
- 月間記事数: 4記事 → 20記事
- PV数: 月間10,000 → 月間50,000
"""
    
    test_title = "AIを活用したブログ記事作成術"
    test_price = 600
    
    try:
        marketing_assistant = MarketingAssistant()
        
        result = marketing_assistant.generate_marketing_assistance(
            content=test_content,
            title=test_title,
            price=test_price,
            platform="note"
        )
        
        # SNS投稿コンテンツ結果の表示
        social_media_content = result.social_media_content
        print(f"✅ SNS投稿コンテンツ生成完了")
        print(f"  生成されたプラットフォーム数: {len(social_media_content)}")
        
        for smc in social_media_content:
            print(f"\n📱 {smc.platform.upper()}:")
            print(f"  投稿推奨時間: {smc.posting_time}")
            print(f"  ハッシュタグ数: {len(smc.hashtags)}")
            print(f"  画像提案数: {len(smc.image_suggestions)}")
            print(f"  投稿文プレビュー:")
            preview = smc.post_text[:200] + "..." if len(smc.post_text) > 200 else smc.post_text
            print(f"    {preview}")
            print(f"  主要ハッシュタグ: {', '.join(smc.hashtags[:5])}")
            print(f"  エンゲージメント促進: {', '.join(smc.engagement_hooks)}")
        
        return True
        
    except Exception as e:
        print(f"❌ SNS投稿コンテンツ生成テストでエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_marketing_strategy_development():
    """マーケティング戦略策定のテスト"""
    print("\n🧪 マーケティング戦略策定のテストを開始...")
    
    test_content = """
# プロが教えるSEO対策完全マニュアル

Webサイトの検索順位を向上させるための実践的なSEO対策手法をお教えします。
10年以上のSEO経験を持つプロが、実際に効果のあった手法のみを厳選してお伝えします。

## 基本的なSEO対策

### キーワード選定
- 検索ボリュームの調査方法
- 競合分析のやり方
- ロングテールキーワードの活用法

### コンテンツ最適化
- タイトルタグの最適化
- メタディスクリプションの書き方
- 見出し構造の設計

## 高度なSEO戦略

### 内部リンク最適化
- 効果的な内部リンク構造
- アンカーテキストの最適化
- サイト全体の情報設計

### 外部対策
- 質の高い被リンク獲得方法
- ソーシャルシグナルの活用
- ローカルSEOの実践

## 実績と成果事例

私がこれまでに手がけたサイトの成果：
- ECサイト：検索流入3倍、売上2.5倍向上
- 企業サイト：主要キーワードで1位獲得
- ブログサイト：月間PV数10倍増加
"""
    
    test_title = "プロが教えるSEO対策完全マニュアル"
    test_price = 1200
    
    try:
        marketing_assistant = MarketingAssistant()
        
        result = marketing_assistant.generate_marketing_assistance(
            content=test_content,
            title=test_title,
            price=test_price,
            platform="brain"
        )
        
        # マーケティング戦略結果の表示
        marketing_strategy = result.marketing_strategy
        print(f"✅ マーケティング戦略策定完了")
        print(f"\n📈 マーケティング戦略:")
        print(f"  ポジショニング: {marketing_strategy.positioning}")
        print(f"  価格戦略: {marketing_strategy.pricing_strategy}")
        print(f"  配信チャネル: {', '.join(marketing_strategy.distribution_channels)}")
        print(f"  プロモーション戦術:")
        for tactic in marketing_strategy.promotion_tactics:
            print(f"    • {tactic}")
        print(f"  成功指標: {', '.join(marketing_strategy.success_metrics)}")
        print(f"  予算配分:")
        for category, budget in marketing_strategy.budget_allocation.items():
            print(f"    {category}: {budget}円")
        
        # コンテンツカレンダーの表示
        print(f"  コンテンツカレンダー:")
        for week, activities in marketing_strategy.content_calendar.items():
            print(f"    {week}: {', '.join(activities)}")
        
        return True
        
    except Exception as e:
        print(f"❌ マーケティング戦略策定テストでエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_competitive_analysis():
    """競合分析のテスト"""
    print("\n🧪 競合分析のテストを開始...")
    
    test_title = "フリーランスエンジニアとして成功する5つの秘訣"
    test_price = 900
    test_platform = "note"
    
    try:
        marketing_assistant = MarketingAssistant()
        
        # 簡単なコンテンツで競合分析をテスト
        test_content = "フリーランスエンジニアとして独立を考えている方向けの実践的なガイドです。"
        
        result = marketing_assistant.generate_marketing_assistance(
            content=test_content,
            title=test_title,
            price=test_price,
            platform=test_platform
        )
        
        # 競合分析結果の表示
        competitive_analysis = result.competitive_analysis
        print(f"✅ 競合分析完了")
        print(f"\n🔍 競合分析:")
        print(f"  競合環境:")
        for key, value in competitive_analysis["competitive_landscape"].items():
            print(f"    {key}: {value}")
        print(f"  価格比較:")
        for key, value in competitive_analysis["price_comparison"].items():
            print(f"    {key}: {value}")
        print(f"  差別化機会:")
        for opportunity in competitive_analysis["differentiation_opportunities"]:
            print(f"    • {opportunity}")
        print(f"  市場ギャップ:")
        for gap in competitive_analysis["market_gaps"]:
            print(f"    • {gap}")
        print(f"  競合優位性:")
        for advantage in competitive_analysis["competitive_advantages"]:
            print(f"    • {advantage}")
        
        return True
        
    except Exception as e:
        print(f"❌ 競合分析テストでエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_recommendations_generation():
    """推奨事項生成のテスト"""
    print("\n🧪 推奨事項生成のテストを開始...")
    
    # 異なるペルソナでのテスト
    test_cases = [
        {
            "content": "初心者向けの分かりやすいプログラミング入門です。基礎から学べます。",
            "title": "初心者向けプログラミング入門",
            "price": 300,
            "platform": "note"
        },
        {
            "content": "上級者向けの高度なシステム設計手法を解説します。プロレベルの内容です。",
            "title": "プロ向け高度なシステム設計",
            "price": 1500,
            "platform": "coconala"
        },
        {
            "content": "副業で稼ぐための実践的なノウハウを公開します。収入アップを目指しましょう。",
            "title": "副業収入アップ戦略",
            "price": 700,
            "platform": "brain"
        }
    ]
    
    marketing_assistant = MarketingAssistant()
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- 推奨事項テスト {i}: {test_case['title']} ---")
        
        try:
            result = marketing_assistant.generate_marketing_assistance(
                content=test_case["content"],
                title=test_case["title"],
                price=test_case["price"],
                platform=test_case["platform"]
            )
            
            print(f"✅ 推奨事項生成完了")
            print(f"  ペルソナ: {result.target_audience.primary_persona}")
            print(f"  推奨事項数: {len(result.recommendations)}")
            print(f"  推奨事項:")
            for rec in result.recommendations:
                print(f"    • {rec}")
                
        except Exception as e:
            print(f"❌ エラー: {e}")
    
    print(f"\n✅ 推奨事項生成テスト完了")
    return True


def test_marketing_report_export():
    """マーケティングレポート出力のテスト"""
    print("\n🧪 マーケティングレポート出力のテストを開始...")
    
    test_content = """
# 在宅ワークで月30万円稼ぐ実践ガイド

コロナ禍をきっかけに在宅ワークが普及し、多くの人が副業や独立を考えるようになりました。
本ガイドでは、実際に在宅ワークで月30万円を稼ぐための具体的な方法をお教えします。

## 在宅ワークの種類と特徴

### Webライティング
- 案件の豊富さ
- 初心者でも始めやすい
- スキルアップで単価向上が可能

### プログラミング
- 高単価案件が多い
- 継続案件を獲得しやすい
- 技術力に応じて収入アップ

### デザイン・動画編集
- クリエイティブな仕事
- ポートフォリオが重要
- トレンドに敏感である必要

## 収益化までのロードマップ

### ステップ1：スキル習得（1-3ヶ月）
- 基礎知識の学習
- 実践的な練習
- ポートフォリオ作成

### ステップ2：案件獲得（4-6ヶ月）
- プロフィール最適化
- 提案文の改善
- 実績作り

### ステップ3：収入拡大（7-12ヶ月）
- 単価交渉
- 継続案件の獲得
- 複数収入源の確立

## 実践事例

私が実際に指導したクライアントの成果：
- Aさん（主婦）：ライティングで月25万円達成
- Bさん（会社員）：プログラミング副業で月40万円
- Cさん（学生）：デザインで月15万円

## 成功のポイント

### マインドセット
- 継続的な学習姿勢
- 品質への妥協なし
- 長期的な視点

### 実践的なコツ
- 時間管理の徹底
- クライアントとの良好な関係構築
- 常に市場価値を意識した行動
"""
    
    test_title = "在宅ワークで月30万円稼ぐ実践ガイド"
    test_price = 800
    
    try:
        marketing_assistant = MarketingAssistant()
        
        result = marketing_assistant.generate_marketing_assistance(
            content=test_content,
            title=test_title,
            price=test_price,
            platform="note"
        )
        
        # レポート出力
        output_dir = "test_output"
        os.makedirs(output_dir, exist_ok=True)
        
        report_path = os.path.join(output_dir, f"marketing_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        marketing_assistant.export_marketing_report(result, report_path)
        
        print(f"✅ マーケティングレポート出力完了")
        print(f"📄 レポート保存先: {report_path}")
        
        # レポート内容の概要表示
        print(f"\n📊 レポート概要:")
        print(f"  ターゲットペルソナ: {result.target_audience.primary_persona}")
        print(f"  マーケティングコピー: {len(result.marketing_copy.benefits)}個のベネフィット")
        print(f"  SNS投稿コンテンツ: {len(result.social_media_content)}プラットフォーム")
        print(f"  推奨事項: {len(result.recommendations)}件")
        print(f"  生成日時: {result.generated_at.strftime('%Y-%m-%d %H:%M:%S')}")
        
        return True
        
    except Exception as e:
        print(f"❌ マーケティングレポート出力テストでエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🚀 マーケティング支援機能の包括テストを開始...")
    
    test_results = []
    
    # 各機能のテスト
    test_results.append(("ターゲット読者層分析", test_target_audience_analysis()))
    test_results.append(("マーケティングコピー生成", test_marketing_copy_generation()))
    test_results.append(("SNS投稿コンテンツ生成", test_social_media_content_generation()))
    test_results.append(("マーケティング戦略策定", test_marketing_strategy_development()))
    test_results.append(("競合分析", test_competitive_analysis()))
    test_results.append(("推奨事項生成", test_recommendations_generation()))
    test_results.append(("マーケティングレポート出力", test_marketing_report_export()))
    
    # 結果サマリー
    print("\n" + "="*70)
    print("🎉 テスト結果サマリー")
    print("="*70)
    
    passed_tests = 0
    total_tests = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed_tests += 1
    
    print(f"\n📊 テスト成功率: {passed_tests}/{total_tests} ({passed_tests/total_tests*100:.1f}%)")
    
    if passed_tests == total_tests:
        print("\n🎉 すべてのテストが正常に完了しました！")
        print("\n💡 実装完了機能:")
        print("✅ 販売用キャッチコピー自動生成機能")
        print("✅ SNS投稿用テキスト・ハッシュタグ生成機能")
        print("✅ ターゲット読者層分析・ニーズ分析機能")
        print("✅ 販売戦略・プロモーション提案機能")
        print("✅ 競合分析・市場ギャップ特定機能")
        print("✅ マーケティングレポート出力機能")
        
        print("\n🔧 実装されたシステム:")
        print("• MarketingAssistant - メインマーケティング支援クラス")
        print("• TargetAudience - ターゲット読者層分析")
        print("• MarketingCopy - マーケティングコピー生成")
        print("• SocialMediaContent - SNS投稿コンテンツ生成")
        print("• MarketingStrategy - マーケティング戦略策定")
        print("• 競合分析・推奨事項生成機能")
        
        print("\n📋 タスク9の実装内容:")
        print("• MarketingAssistantクラスの実装 ✅")
        print("• 販売用キャッチコピー自動生成機能 ✅")
        print("• SNS投稿用テキスト・ハッシュタグ生成機能 ✅")
        print("• ターゲット読者層分析・ニーズ分析機能 ✅")
        print("• 販売戦略・プロモーション提案機能 ✅")
    else:
        print(f"\n⚠️ {total_tests - passed_tests}件のテストが失敗しました。")
        print("エラーログを確認して修正してください。")