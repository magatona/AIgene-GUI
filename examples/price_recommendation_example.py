#!/usr/bin/env python3
"""
価格推奨システムの使用例

価格推奨システムの基本的な使用方法と実践例を示すサンプルコード。
"""

import os
import sys
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.quality.price_recommender import PriceRecommender
from src.quality.quality_assessor import QualityAssessor, QualityScore


def example_basic_price_recommendation():
    """基本的な価格推奨の例"""
    print("📝 基本的な価格推奨の例")
    print("="*50)
    
    # サンプルコンテンツ
    sample_content = """
# AIを活用したブログ記事作成の完全ガイド

## はじめに

現代のデジタルマーケティングにおいて、質の高いコンテンツを効率的に作成することは重要な課題です。
本記事では、AI技術を活用して、従来の作業時間を大幅に短縮しながら高品質な記事を作成する具体的な手法を解説します。

## AI記事作成の基本原理

### 1. 自然言語処理技術の活用

最新のGPT-4やClaude 3.5 Sonnetなどの大規模言語モデルは、人間レベルの文章生成能力を持っています。
これらのAIを効果的に活用するためには、以下の要素が重要です：

- 適切なプロンプト設計
- コンテキストの最適化
- 出力品質の制御
- 継続的な改善プロセス

### 2. 効率化のためのワークフロー設計

AI記事作成を成功させるためには、体系的なワークフローが必要です。
私が3年間の実践で確立した手法は以下の通りです：

#### ステップ1: トピック分析と構造設計
1. キーワード調査の実施
2. 競合記事の分析
3. 記事構造の設計
4. 目標読者の明確化

#### ステップ2: AI プロンプトの最適化
1. 基本プロンプトの作成
2. コンテキスト情報の追加
3. 出力形式の指定
4. 品質制御パラメータの設定

#### ステップ3: 生成と品質向上
1. 初回生成の実行
2. 品質評価の実施
3. 必要に応じた修正・改善
4. 最終チェックと公開

## 実践的な活用事例

### 事例1: テクノロジー系記事の作成

私が運営するテクノロジーブログでは、AI活用により記事作成時間を80%短縮しました。
具体的な成果：
- 従来: 1記事あたり8時間 → AI活用後: 1.5時間
- 月間記事数: 4記事 → 20記事
- PV数: 月間10,000 → 月間50,000

### 事例2: ビジネス系コンテンツの量産

クライアント企業のオウンドメディア運営では、以下の結果を達成：
- コンテンツ制作コスト: 70%削減
- 記事品質スコア: 平均85点以上を維持
- SEO順位: 上位10位以内の記事が3倍に増加

## 具体的な実装手順

### 必要なツールとリソース

1. **AI プラットフォーム**
   - OpenAI GPT-4 API
   - Anthropic Claude API
   - Google Gemini Pro

2. **支援ツール**
   - キーワード調査ツール（Ahrefs、SEMrush）
   - 競合分析ツール
   - 品質評価システム

3. **技術的要件**
   - Python 3.8以上
   - API キーの取得
   - 基本的なプログラミング知識

## まとめ

AI を活用した記事作成は、適切な手法と継続的な改善により、大幅な効率化と品質向上を実現できます。
本記事で紹介した手法を実践することで、あなたも短期間で高品質なコンテンツを量産できるようになるでしょう。

重要なポイント：
- 体系的なワークフローの構築
- 品質管理システムの導入
- 継続的な改善と最適化
- 収益化戦略の明確化

今すぐ始められるアクションプラン：
1. AI プラットフォームのアカウント作成
2. 基本的なプロンプトテンプレートの作成
3. 小規模なテスト記事での検証
4. 結果分析と改善点の特定
5. 本格的な運用開始

この手法をマスターすることで、コンテンツ制作の生産性を劇的に向上させ、新たな収益機会を創出できます。
"""
    
    # 価格推奨システムの初期化（AI評価を無効化）
    price_recommender = PriceRecommender()
    price_recommender.quality_assessor = QualityAssessor(use_ai_evaluation=False)
    
    # 価格推奨の実行
    recommendation = price_recommender.recommend_price(
        content=sample_content,
        topic="AI記事作成術",
        platform="note"
    )
    
    # 結果の表示
    print(f"📊 コンテンツ分析:")
    print(f"  文字数: {len(sample_content)}文字")
    print(f"  トピック: AI記事作成術")
    print(f"  プラットフォーム: note")
    
    print(f"\n💰 価格推奨結果:")
    print(f"  推奨価格: {recommendation.recommended_price}円")
    print(f"  価格帯: {recommendation.price_range[0]}円 〜 {recommendation.price_range[1]}円")
    print(f"  信頼度: {recommendation.confidence_level}")
    
    print(f"\n📈 価格決定要因:")
    factors = recommendation.price_factors
    print(f"  文字数スコア: {factors.word_count_score}/25点")
    print(f"  品質スコア: {factors.quality_score}/25点")
    print(f"  独自性スコア: {factors.originality_score}/25点")
    print(f"  専門性スコア: {factors.expertise_score}/25点")
    print(f"  総合スコア: {factors.total_score}/100点")
    
    print(f"\n💡 価格設定理由:")
    print(f"  {recommendation.reasoning}")
    
    print(f"\n✨ 価値正当化:")
    print(f"  {recommendation.value_justification}")


def example_platform_comparison():
    """プラットフォーム別価格比較の例"""
    print("\n\n📱 プラットフォーム別価格比較の例")
    print("="*50)
    
    sample_content = "AI技術を活用したマーケティング自動化の実践ガイド。" * 100  # 約3000文字
    topic = "AIマーケティング自動化"
    
    price_recommender = PriceRecommender()
    price_recommender.quality_assessor = QualityAssessor(use_ai_evaluation=False)
    platforms = ["note", "coconala", "brain"]
    
    results = {}
    
    for platform in platforms:
        recommendation = price_recommender.recommend_price(
            content=sample_content,
            topic=topic,
            platform=platform
        )
        results[platform] = recommendation
        
        print(f"\n🔹 {platform}:")
        print(f"  推奨価格: {recommendation.recommended_price}円")
        print(f"  価格帯: {recommendation.price_range[0]}円 〜 {recommendation.price_range[1]}円")
        print(f"  信頼度: {recommendation.confidence_level}")
    
    # 価格差の分析
    prices = [results[p].recommended_price for p in platforms]
    max_price = max(prices)
    min_price = min(prices)
    
    print(f"\n📊 プラットフォーム間価格差:")
    print(f"  最高価格: {max_price}円")
    print(f"  最低価格: {min_price}円")
    print(f"  価格差: {max_price - min_price}円")


def example_quality_impact_on_price():
    """品質が価格に与える影響の例"""
    print("\n\n📊 品質が価格に与える影響の例")
    print("="*50)
    
    price_recommender = PriceRecommender()
    price_recommender.quality_assessor = QualityAssessor(use_ai_evaluation=False)
    
    # 異なる品質レベルのコンテンツをシミュレート
    quality_scenarios = [
        {
            "name": "低品質コンテンツ",
            "content": "簡単な説明です。" * 50,  # 約500文字
            "quality_score": QualityScore(50, 45, 40, 55, 48, 48, "D", {"word_count": 500})
        },
        {
            "name": "標準品質コンテンツ",
            "content": "詳細な解説を含む実用的なガイドです。" * 100,  # 約2000文字
            "quality_score": QualityScore(75, 78, 70, 80, 72, 75, "B", {"word_count": 2000})
        },
        {
            "name": "高品質コンテンツ",
            "content": "専門的で実践的な内容を含む包括的なガイドです。AI、機械学習、システム設計について詳細に解説。" * 150,  # 約5000文字
            "quality_score": QualityScore(92, 88, 85, 90, 87, 88, "S", {"word_count": 5000})
        }
    ]
    
    for scenario in quality_scenarios:
        recommendation = price_recommender.recommend_price(
            content=scenario["content"],
            topic="技術解説記事",
            platform="note",
            quality_score=scenario["quality_score"]
        )
        
        print(f"\n🔹 {scenario['name']}:")
        print(f"  文字数: {len(scenario['content'])}文字")
        print(f"  品質スコア: {scenario['quality_score'].total}/100点 ({scenario['quality_score'].grade})")
        print(f"  推奨価格: {recommendation.recommended_price}円")
        print(f"  価格帯: {recommendation.price_range[0]}円 〜 {recommendation.price_range[1]}円")


def example_market_trend_analysis():
    """市場トレンド分析の例"""
    print("\n\n📈 市場トレンド分析の例")
    print("="*50)
    
    price_recommender = PriceRecommender()
    price_recommender.quality_assessor = QualityAssessor(use_ai_evaluation=False)
    
    # 各プラットフォームの市場トレンド分析
    platforms = ["note", "coconala", "brain"]
    
    for platform in platforms:
        trend_analysis = price_recommender.analyze_market_trends("技術記事", platform)
        
        print(f"\n🔹 {platform} 市場分析:")
        print(f"  市場平均価格: {trend_analysis['average_market_price']}円")
        print(f"  価格帯: {trend_analysis['price_range'][0]}円 〜 {trend_analysis['price_range'][1]}円")
        print(f"  市場セグメント数: {trend_analysis['market_segments']}")
        
        recommendations = trend_analysis['recommendations']
        print(f"  推奨価格レベル:")
        print(f"    エントリー: {recommendations['entry_level']}円")
        print(f"    スタンダード: {recommendations['standard']}円")
        print(f"    プレミアム: {recommendations['premium']}円")
        
        if trend_analysis['market_insights']:
            print(f"  市場インサイト:")
            for insight in trend_analysis['market_insights']:
                print(f"    • {insight}")


def example_export_price_report():
    """価格分析レポート出力の例"""
    print("\n\n📄 価格分析レポート出力の例")
    print("="*50)
    
    sample_content = """
# プロフェッショナル向けPython自動化スクリプト集

## 概要
業務効率化のための実践的なPython自動化スクリプトを紹介します。

## 主要スクリプト

### 1. ファイル整理自動化
- 拡張子別フォルダ分類
- 重複ファイル検出・削除
- バックアップ自動作成

### 2. データ処理自動化
- CSV/Excel データ変換
- API データ取得・整形
- レポート自動生成

### 3. システム監視自動化
- ログ監視・アラート
- パフォーマンス測定
- 自動復旧スクリプト

## 実装例

各スクリプトには詳細なコメントと使用例を含めています。
初心者でも理解しやすいよう、段階的に解説しています。

## 応用方法

これらのスクリプトを組み合わせることで、
より複雑な業務プロセスの自動化が可能になります。
""" * 3  # 約3000文字
    
    price_recommender = PriceRecommender()
    price_recommender.quality_assessor = QualityAssessor(use_ai_evaluation=False)
    
    recommendation = price_recommender.recommend_price(
        content=sample_content,
        topic="Python自動化 プロ向け",
        platform="coconala"
    )
    
    # レポート出力
    output_dir = "examples/output"
    os.makedirs(output_dir, exist_ok=True)
    
    report_path = os.path.join(output_dir, f"price_analysis_example_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
    price_recommender.export_price_analysis(recommendation, report_path)
    
    print(f"📊 価格分析結果:")
    print(f"  推奨価格: {recommendation.recommended_price}円")
    print(f"  信頼度: {recommendation.confidence_level}")
    print(f"  レポート出力: {report_path}")
    
    print(f"\n💡 レポートには以下の情報が含まれます:")
    print(f"  • 価格推奨の詳細")
    print(f"  • 価格決定要因の分析")
    print(f"  • 市場価格との比較")
    print(f"  • 代替価格提案")
    print(f"  • 価格設定の正当化")


if __name__ == "__main__":
    print("🚀 価格推奨システムの使用例")
    print("="*60)
    
    try:
        # 基本的な価格推奨
        example_basic_price_recommendation()
        
        # プラットフォーム別比較
        example_platform_comparison()
        
        # 品質の価格への影響
        example_quality_impact_on_price()
        
        # 市場トレンド分析
        example_market_trend_analysis()
        
        # レポート出力
        example_export_price_report()
        
        print("\n" + "="*60)
        print("✅ すべての使用例が正常に実行されました！")
        print("="*60)
        
        print("\n💡 価格推奨システムの主要機能:")
        print("• コンテンツ価値の自動分析")
        print("• 文字数・品質・独自性・専門性による価格算出")
        print("• プラットフォーム別価格最適化")
        print("• 市場価格との比較分析")
        print("• 代替価格提案")
        print("• 詳細な価格分析レポート出力")
        
        print("\n🎯 実用的な活用方法:")
        print("• 有料記事の適正価格設定")
        print("• プラットフォーム別価格戦略")
        print("• コンテンツ品質向上の指針")
        print("• 市場競争力の分析")
        
    except Exception as e:
        print(f"\n❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()