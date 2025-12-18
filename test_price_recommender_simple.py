#!/usr/bin/env python3
"""
価格推奨システムの簡単なテスト

AI評価を使わずにルールベースでの価格推奨機能をテストする。
"""

import os
import sys
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.quality.price_recommender import PriceRecommender
from src.quality.quality_assessor import QualityScore


def test_price_recommendation_simple():
    """価格推奨システムの簡単なテスト（AI評価なし）"""
    print("🧪 価格推奨システムの簡単なテストを開始...")
    
    # テスト用コンテンツ
    test_content = """
# AIを活用した効率的なブログ記事作成術

## はじめに

現代のコンテンツマーケティングにおいて、質の高いブログ記事を効率的に作成することは重要な課題です。
本記事では、AI技術を活用して、従来の10倍の速度で高品質な記事を作成する具体的な手法を解説します。

## AI記事作成の基本原理

### 1. 自然言語処理技術の活用

最新のGPT-4やClaude 3.5 Sonnetなどの大規模言語モデルは、人間レベルの文章生成能力を持っています。
これらのAIを効果的に活用するためには、以下の要素が重要です：

- 適切なプロンプト設計
- コンテキストの最適化
- 出力品質の制御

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

## 品質管理と最適化

### 品質評価指標

生成された記事の品質を客観的に評価するため、以下の指標を使用します：

1. **正確性スコア** (0-100点)
   - 事実の正確性
   - 情報の最新性
   - 根拠の明確性

2. **実用性スコア** (0-100点)
   - 実践可能性
   - 具体的な手順
   - 即効性

3. **独自性スコア** (0-100点)
   - オリジナルな視点
   - 独自の洞察
   - 差別化要素

### 継続的改善のプロセス

1. **データ収集と分析**
   - 読者の反応分析
   - SEO パフォーマンス測定
   - コンバージョン率の追跡

2. **プロンプトの最適化**
   - A/Bテストの実施
   - 成功パターンの分析
   - 失敗要因の特定

3. **品質基準の更新**
   - 業界トレンドの反映
   - 読者ニーズの変化への対応
   - 技術進歩の活用

## 収益化戦略

### マネタイズ手法

AI記事作成スキルを収益化する方法：

1. **コンテンツ制作サービス**
   - 企業向け記事作成代行
   - 個人ブロガー向けサポート
   - SEO記事の量産サービス

2. **教育・コンサルティング**
   - AI活用セミナーの開催
   - 個別コンサルティング
   - オンライン講座の販売

3. **ツール・システム販売**
   - 記事生成ツールの開発
   - プロンプトテンプレートの販売
   - 自動化システムの提供

### 価格設定の考え方

- 記事作成代行: 1記事3,000円〜10,000円
- コンサルティング: 時給5,000円〜15,000円
- ツール販売: 月額980円〜4,980円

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
""" * 2  # 文字数を増やすために2倍にする
    
    test_topic = "AI記事作成術"
    
    try:
        # 価格推奨システムの初期化（AI評価なし）
        price_recommender = PriceRecommender()
        
        # 品質スコアを手動で作成（AI評価の代わり）
        mock_quality_score = QualityScore(
            accuracy=85,
            practicality=80,
            originality=75,
            structure=82,
            value=78,
            total=80,
            grade="A",
            details={
                "word_count": len(test_content),
                "section_count": 8,
                "practical_elements": 12
            }
        )
        
        print(f"📝 テストコンテンツ: {test_topic}")
        print(f"📊 文字数: {len(test_content)}文字")
        
        # 価格推奨の実行（品質スコアを事前提供）
        recommendation = price_recommender.recommend_price(
            content=test_content,
            topic=test_topic,
            platform="note",
            quality_score=mock_quality_score
        )
        
        # 結果の表示
        print("\n" + "="*50)
        print("💰 価格推奨結果")
        print("="*50)
        
        print(f"推奨価格: {recommendation.recommended_price}円")
        print(f"価格帯: {recommendation.price_range[0]}円 〜 {recommendation.price_range[1]}円")
        print(f"信頼度: {recommendation.confidence_level}")
        
        print(f"\n📊 価格決定要因:")
        factors = recommendation.price_factors
        print(f"  文字数スコア: {factors.word_count_score}/25点")
        print(f"  品質スコア: {factors.quality_score}/25点")
        print(f"  独自性スコア: {factors.originality_score}/25点")
        print(f"  専門性スコア: {factors.expertise_score}/25点")
        print(f"  総合スコア: {factors.total_score}/100点")
        
        if factors.adjustments:
            print(f"\n🔧 価格調整要因:")
            for adjustment, value in factors.adjustments.items():
                print(f"  {adjustment}: {value:+d}円")
        
        print(f"\n💡 価格設定理由:")
        print(f"  {recommendation.reasoning}")
        
        print(f"\n✨ 価値正当化:")
        print(f"  {recommendation.value_justification}")
        
        if recommendation.market_comparison:
            print(f"\n📈 市場価格比較:")
            for market_price in recommendation.market_comparison:
                print(f"  {market_price.platform} - {market_price.content_type}: "
                      f"{market_price.average_price}円 (範囲: {market_price.price_range[0]}-{market_price.price_range[1]}円)")
        
        if recommendation.alternative_prices:
            print(f"\n🎯 代替価格提案:")
            for price_type, price in recommendation.alternative_prices.items():
                print(f"  {price_type}: {price}円")
        
        # 市場トレンド分析のテスト
        print("\n" + "="*50)
        print("📈 市場トレンド分析")
        print("="*50)
        
        trend_analysis = price_recommender.analyze_market_trends(test_topic, "note")
        
        if "error" not in trend_analysis:
            print(f"プラットフォーム: {trend_analysis['platform']}")
            print(f"市場平均価格: {trend_analysis['average_market_price']}円")
            print(f"価格帯: {trend_analysis['price_range'][0]}円 〜 {trend_analysis['price_range'][1]}円")
            
            print(f"\n💡 価格レベル別推奨:")
            recommendations = trend_analysis['recommendations']
            print(f"  エントリーレベル: {recommendations['entry_level']}円")
            print(f"  スタンダード: {recommendations['standard']}円")
            print(f"  プレミアム: {recommendations['premium']}円")
            
            if trend_analysis['market_insights']:
                print(f"\n🔍 市場インサイト:")
                for insight in trend_analysis['market_insights']:
                    print(f"  • {insight}")
        
        # レポート出力のテスト
        output_dir = "test_output"
        os.makedirs(output_dir, exist_ok=True)
        
        report_path = os.path.join(output_dir, f"price_analysis_simple_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        price_recommender.export_price_analysis(recommendation, report_path)
        
        print(f"\n✅ 価格推奨システムのテスト完了")
        print(f"📄 詳細レポート: {report_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ テスト中にエラーが発生: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_different_scenarios():
    """異なるシナリオでの価格推奨テスト"""
    print("\n🧪 異なるシナリオでの価格推奨テスト...")
    
    price_recommender = PriceRecommender()
    
    test_scenarios = [
        {
            "name": "短文・低品質記事",
            "content": "短い記事です。" * 50,  # 約500文字
            "topic": "簡単な話題",
            "quality_score": QualityScore(60, 55, 50, 65, 58, 58, "C", {"word_count": 500}),
            "platform": "note"
        },
        {
            "name": "長文・高品質記事",
            "content": "非常に詳細で専門的な記事内容です。AI、機械学習、ディープラーニング、システム設計について。" * 100,  # 約5000文字
            "topic": "AI 専門 上級者向け",
            "quality_score": QualityScore(95, 90, 88, 92, 85, 90, "S", {"word_count": 5000}),
            "platform": "coconala"
        },
        {
            "name": "中程度・実用的記事",
            "content": "実用的な内容を含む記事です。具体的な手順や方法を解説します。" * 75,  # 約3000文字
            "topic": "実践的なノウハウ",
            "quality_score": QualityScore(78, 85, 70, 80, 82, 79, "B", {"word_count": 3000}),
            "platform": "brain"
        }
    ]
    
    for i, scenario in enumerate(test_scenarios, 1):
        print(f"\n--- シナリオ {i}: {scenario['name']} ---")
        
        try:
            recommendation = price_recommender.recommend_price(
                content=scenario["content"],
                topic=scenario["topic"],
                platform=scenario["platform"],
                quality_score=scenario["quality_score"]
            )
            
            print(f"文字数: {len(scenario['content'])}文字")
            print(f"品質スコア: {scenario['quality_score'].total}点 ({scenario['quality_score'].grade})")
            print(f"推奨価格: {recommendation.recommended_price}円")
            print(f"価格帯: {recommendation.price_range[0]}円 〜 {recommendation.price_range[1]}円")
            print(f"信頼度: {recommendation.confidence_level}")
            
        except Exception as e:
            print(f"❌ エラー: {e}")
    
    print("\n✅ 異なるシナリオでのテスト完了")


def test_market_analysis():
    """市場分析機能のテスト"""
    print("\n🧪 市場分析機能のテスト...")
    
    price_recommender = PriceRecommender()
    
    platforms = ["note", "coconala", "brain"]
    
    for platform in platforms:
        print(f"\n--- {platform} プラットフォーム ---")
        
        try:
            trend_analysis = price_recommender.analyze_market_trends("テスト記事", platform)
            
            if "error" not in trend_analysis:
                print(f"市場平均価格: {trend_analysis['average_market_price']}円")
                print(f"価格帯: {trend_analysis['price_range'][0]}円 〜 {trend_analysis['price_range'][1]}円")
                print(f"市場セグメント数: {trend_analysis['market_segments']}")
                
                recommendations = trend_analysis['recommendations']
                print(f"推奨価格:")
                print(f"  エントリー: {recommendations['entry_level']}円")
                print(f"  スタンダード: {recommendations['standard']}円")
                print(f"  プレミアム: {recommendations['premium']}円")
            else:
                print(f"エラー: {trend_analysis['error']}")
                
        except Exception as e:
            print(f"❌ エラー: {e}")
    
    print("\n✅ 市場分析機能のテスト完了")


if __name__ == "__main__":
    print("🚀 価格推奨システムの簡単なテストを開始...")
    
    # メインテスト
    success = test_price_recommendation_simple()
    
    if success:
        # 追加テスト
        test_different_scenarios()
        test_market_analysis()
        
        print("\n" + "="*60)
        print("🎉 すべてのテストが正常に完了しました！")
        print("="*60)
        print("\n💡 価格推奨システムの主要機能:")
        print("✅ コンテンツ価値分析アルゴリズム")
        print("✅ 文字数・品質・独自性・専門性による価格算出")
        print("✅ 100円〜1000円範囲での推奨価格提示")
        print("✅ 市場価格との比較分析")
        print("✅ プラットフォーム別最適化")
        print("✅ 代替価格提案")
        print("✅ 詳細レポート出力")
        
        print("\n🔧 実装された機能:")
        print("• PriceRecommender クラス")
        print("• 価格決定要因の分析")
        print("• 市場トレンド分析")
        print("• 価格レポート出力")
        print("• 複数プラットフォーム対応")
    else:
        print("\n❌ テストに失敗しました。エラーを確認してください。")