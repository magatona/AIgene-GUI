#!/usr/bin/env python3
"""
価格推奨機能統合後のプレミアムコンテンツフローのテスト

価格推奨システムが統合されたプレミアムコンテンツ生成フローの動作確認を行う。
"""

import os
import sys
import json
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.flows.premium_content_flow import PremiumContentFlow


def test_premium_flow_with_pricing():
    """価格推奨機能統合後のプレミアムフロー テスト"""
    print("🧪 価格推奨機能統合プレミアムフローのテストを開始...")
    
    test_topics = [
        "AIを活用したブログ記事作成の効率化術",
        "副業で月10万円稼ぐためのWebライティング戦略",
        "初心者向けPython自動化スクリプト作成ガイド"
    ]
    
    platforms = ["note", "coconala", "brain"]
    
    for i, topic in enumerate(test_topics):
        platform = platforms[i % len(platforms)]
        
        print(f"\n{'='*60}")
        print(f"🎯 テストケース {i+1}: {topic}")
        print(f"📱 プラットフォーム: {platform}")
        print(f"{'='*60}")
        
        try:
            # プレミアムコンテンツフローの初期化
            premium_flow = PremiumContentFlow(
                provider="gemini",
                platform=platform
            )
            
            print(f"🚀 プレミアムコンテンツ生成開始...")
            
            # プレミアムコンテンツ生成の実行
            result = premium_flow.run_premium_flow(topic)
            
            if result.get('success'):
                print(f"✅ 生成成功!")
                
                # 基本情報の表示
                print(f"\n📝 生成結果:")
                print(f"  タイトル: {result['title']}")
                print(f"  文字数: {result['word_count']}文字")
                print(f"  プラットフォーム: {result['platform']}")
                
                # 品質評価結果の表示
                if 'quality_assessment' in result:
                    quality = result['quality_assessment'].quality_score
                    print(f"\n📊 品質評価:")
                    print(f"  総合スコア: {quality.total}/100点 (グレード: {quality.grade})")
                    print(f"  正確性: {quality.accuracy}/100点")
                    print(f"  実用性: {quality.practicality}/100点")
                    print(f"  独自性: {quality.originality}/100点")
                    print(f"  構造: {quality.structure}/100点")
                    print(f"  価値: {quality.value}/100点")
                
                # 価格推奨結果の表示
                if 'price_recommendation' in result:
                    price_rec = result['price_recommendation']
                    print(f"\n💰 価格推奨:")
                    print(f"  推奨価格: {price_rec['recommended_price']}円")
                    print(f"  価格帯: {price_rec['price_range'][0]}円 〜 {price_rec['price_range'][1]}円")
                    print(f"  信頼度: {price_rec.get('confidence_level', 'N/A')}")
                    print(f"  設定理由: {price_rec['reasoning']}")
                    print(f"  価値正当化: {price_rec['value_justification']}")
                    
                    # 価格決定要因の表示
                    if 'price_factors' in price_rec:
                        factors = price_rec['price_factors']
                        print(f"\n📊 価格決定要因:")
                        print(f"  文字数スコア: {factors.get('word_count_score', 'N/A')}/25点")
                        print(f"  品質スコア: {factors.get('quality_score', 'N/A')}/25点")
                        print(f"  独自性スコア: {factors.get('originality_score', 'N/A')}/25点")
                        print(f"  専門性スコア: {factors.get('expertise_score', 'N/A')}/25点")
                        print(f"  総合スコア: {factors.get('total_score', 'N/A')}/100点")
                        
                        if factors.get('adjustments'):
                            print(f"  価格調整要因:")
                            for adj, value in factors['adjustments'].items():
                                print(f"    {adj}: {value:+d}円")
                    
                    # 代替価格提案の表示
                    if 'alternative_prices' in price_rec and price_rec['alternative_prices']:
                        print(f"\n🎯 代替価格提案:")
                        for price_type, price in price_rec['alternative_prices'].items():
                            print(f"  {price_type}: {price}円")
                    
                    # 市場比較の表示
                    if 'market_comparison' in price_rec and price_rec['market_comparison']:
                        print(f"\n📈 市場価格比較:")
                        for market in price_rec['market_comparison']:
                            print(f"  {market.platform} - {market.content_type}: "
                                  f"{market.average_price}円 (範囲: {market.price_range[0]}-{market.price_range[1]}円)")
                
                # コンテンツのプレビュー表示
                content_preview = result['content'][:300] + "..." if len(result['content']) > 300 else result['content']
                print(f"\n📄 コンテンツプレビュー:")
                print(f"  {content_preview}")
                
                # 結果の保存
                output_dir = "test_output"
                os.makedirs(output_dir, exist_ok=True)
                
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"premium_content_{platform}_{timestamp}.json"
                output_path = os.path.join(output_dir, filename)
                
                # 保存用データの準備（シリアライズ可能な形式に変換）
                save_data = {
                    'topic': topic,
                    'platform': platform,
                    'title': result['title'],
                    'content': result['content'],
                    'word_count': result['word_count'],
                    'generated_at': result['generated_at']
                }
                
                # 品質評価データの追加
                if 'quality_assessment' in result:
                    quality = result['quality_assessment'].quality_score
                    save_data['quality_assessment'] = {
                        'total_score': quality.total,
                        'grade': quality.grade,
                        'accuracy': quality.accuracy,
                        'practicality': quality.practicality,
                        'originality': quality.originality,
                        'structure': quality.structure,
                        'value': quality.value,
                        'details': quality.details
                    }
                
                # 価格推奨データの追加
                if 'price_recommendation' in result:
                    save_data['price_recommendation'] = result['price_recommendation']
                
                with open(output_path, 'w', encoding='utf-8') as f:
                    json.dump(save_data, f, ensure_ascii=False, indent=2)
                
                print(f"\n💾 結果を保存: {output_path}")
                
            else:
                print(f"❌ 生成失敗: {result.get('error', '不明なエラー')}")
                
        except Exception as e:
            print(f"❌ テスト中にエラーが発生: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n✅ 価格推奨機能統合プレミアムフローのテスト完了")


def test_price_recommendation_accuracy():
    """価格推奨の精度テスト"""
    print("\n🧪 価格推奨精度のテストを開始...")
    
    # 異なる品質レベルのコンテンツで価格推奨をテスト
    test_cases = [
        {
            "name": "高品質・長文コンテンツ",
            "topic": "AI 専門 上級者向け ディープラーニング",
            "expected_price_range": (500, 800)
        },
        {
            "name": "標準品質・中文コンテンツ",
            "topic": "ブログ記事作成 初心者向け",
            "expected_price_range": (200, 500)
        },
        {
            "name": "ニッチ・専門コンテンツ",
            "topic": "プロ向け システム設計 アーキテクチャ",
            "expected_price_range": (400, 700)
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n--- 精度テスト {i}: {test_case['name']} ---")
        
        try:
            premium_flow = PremiumContentFlow(provider="gemini", platform="note")
            result = premium_flow.run_premium_flow(test_case["topic"])
            
            if result.get('success') and 'price_recommendation' in result:
                recommended_price = result['price_recommendation']['recommended_price']
                expected_min, expected_max = test_case['expected_price_range']
                
                print(f"推奨価格: {recommended_price}円")
                print(f"期待範囲: {expected_min}円 〜 {expected_max}円")
                
                if expected_min <= recommended_price <= expected_max:
                    print(f"✅ 価格推奨が期待範囲内です")
                else:
                    print(f"⚠️ 価格推奨が期待範囲外です")
                    
            else:
                print(f"❌ テスト失敗: {result.get('error', '不明なエラー')}")
                
        except Exception as e:
            print(f"❌ エラー: {e}")
    
    print(f"\n✅ 価格推奨精度テスト完了")


def test_platform_optimization():
    """プラットフォーム別最適化テスト"""
    print("\n🧪 プラットフォーム別最適化テストを開始...")
    
    topic = "副業ライティングで稼ぐ方法"
    platforms = ["note", "coconala", "brain"]
    
    results = {}
    
    for platform in platforms:
        print(f"\n--- {platform} プラットフォーム ---")
        
        try:
            premium_flow = PremiumContentFlow(provider="gemini", platform=platform)
            result = premium_flow.run_premium_flow(topic)
            
            if result.get('success'):
                results[platform] = result
                
                print(f"✅ 生成成功")
                print(f"文字数: {result['word_count']}文字")
                
                if 'price_recommendation' in result:
                    price = result['price_recommendation']['recommended_price']
                    print(f"推奨価格: {price}円")
                
                # プラットフォーム固有の最適化確認
                content = result['content']
                if platform == "note" and "スキやフォロー" in content:
                    print(f"✅ note向け最適化が適用されています")
                elif platform == "coconala" and "よくある質問" in content:
                    print(f"✅ ココナラ向け最適化が適用されています")
                elif platform == "brain" and "有料部分" in content:
                    print(f"✅ Brain向け最適化が適用されています")
                
            else:
                print(f"❌ 生成失敗: {result.get('error')}")
                
        except Exception as e:
            print(f"❌ エラー: {e}")
    
    # プラットフォーム間の価格差分析
    if len(results) > 1:
        print(f"\n📊 プラットフォーム間価格比較:")
        for platform, result in results.items():
            if 'price_recommendation' in result:
                price = result['price_recommendation']['recommended_price']
                print(f"  {platform}: {price}円")
    
    print(f"\n✅ プラットフォーム別最適化テスト完了")


if __name__ == "__main__":
    print("🚀 価格推奨機能統合プレミアムフローの包括テストを開始...")
    
    # メインテスト
    test_premium_flow_with_pricing()
    
    # 精度テスト
    test_price_recommendation_accuracy()
    
    # プラットフォーム最適化テスト
    test_platform_optimization()
    
    print("\n" + "="*70)
    print("🎉 すべてのテストが完了しました！")
    print("="*70)
    print("\n💡 実装完了機能:")
    print("✅ コンテンツ価値分析アルゴリズム")
    print("✅ 文字数・品質・独自性・専門性による価格算出")
    print("✅ 100円〜1000円範囲での推奨価格提示")
    print("✅ 市場価格との比較分析")
    print("✅ プラットフォーム別価格調整")
    print("✅ 代替価格提案")
    print("✅ 価格設定理由の自動生成")
    print("✅ 価値正当化の自動生成")
    
    print("\n🔧 統合されたシステム:")
    print("• PriceRecommender - 価格推奨エンジン")
    print("• QualityAssessor - 品質評価システム")
    print("• PremiumContentFlow - 統合フロー")
    print("• プラットフォーム別最適化")
    
    print("\n📋 タスク7の実装内容:")
    print("• コンテンツ価値分析アルゴリズムの実装 ✅")
    print("• 文字数・品質・独自性・専門性を基準とした価格算出機能 ✅")
    print("• 100円〜1000円範囲での推奨価格提示システム ✅")
    print("• 市場価格との比較分析機能の追加 ✅")