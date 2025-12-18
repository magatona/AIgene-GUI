#!/usr/bin/env python3
"""
独自性・オリジナリティ強化システムの使用例

このスクリプトは、有料コンテンツの独自性を強化する方法を示します。
"""

import os
import sys
import logging

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.quality.originality_enhancer import OriginalityEnhancer
from src.generators.premium_content_generator import PremiumContentGenerator

# ログ設定
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def main():
    """独自性強化の実例デモンストレーション"""
    
    print("🎯 独自性・オリジナリティ強化システム デモ")
    print("=" * 50)
    
    try:
        # 1. 有料コンテンツ生成器の初期化
        print("\n📝 有料コンテンツ生成器を初期化中...")
        generator = PremiumContentGenerator(provider="gemini")
        
        # 2. サンプルコンテンツ
        sample_content = """
# プログラミング学習の効率的な方法

## はじめに
プログラミングを効率的に学習する方法について説明します。

## 基本的な学習ステップ
1. 基礎文法を覚える
2. 簡単なプログラムを作る
3. 実際のプロジェクトに取り組む

## おすすめの学習リソース
- オンライン教材
- 書籍
- 動画チュートリアル

## まとめ
継続的な学習が重要です。
"""
        
        # 3. 競合コンテンツ（模擬データ）
        competitors = [
            {
                'title': 'プログラミング初心者のための学習ガイド',
                'url': 'https://example.com/programming-guide',
                'snippet': 'プログラミング学習の基本的な方法を解説。基礎から応用まで段階的に学習する方法を紹介。'
            },
            {
                'title': '効率的なプログラミング学習法',
                'url': 'https://example.com/efficient-learning',
                'snippet': 'プログラミングを効率的に学ぶためのコツとテクニック。実践的な学習方法を説明。'
            },
            {
                'title': 'プログラミング学習のロードマップ',
                'url': 'https://example.com/learning-roadmap',
                'snippet': 'プログラミング学習の道筋を示すロードマップ。初心者から上級者までの学習計画。'
            }
        ]
        
        # 4. コンテンツギャップ（模擬データ）
        content_gaps = [
            {
                'topic': 'advanced_techniques',
                'gap_type': 'missing_angle',
                'opportunity_score': 85,
                'suggested_approach': '上級者向けの実践的なテクニック'
            },
            {
                'topic': 'personal_experience',
                'gap_type': 'shallow_coverage',
                'opportunity_score': 90,
                'suggested_approach': '実体験に基づく具体的なアドバイス'
            }
        ]
        
        print(f"\n📊 元のコンテンツ:")
        print(f"文字数: {len(sample_content)}文字")
        print(sample_content[:200] + "...")
        
        # 5. 独自性強化の実行
        print(f"\n🔍 独自性・オリジナリティ強化を実行中...")
        
        result = generator.enhance_originality(
            content=sample_content,
            topic="プログラミング学習の効率的な方法",
            competitors=competitors,
            content_gaps=content_gaps
        )
        
        if result['success']:
            print(f"\n✅ 独自性強化完了!")
            
            # 6. 結果の表示
            print(f"\n📈 強化結果:")
            print(f"オリジナリティスコア: {result['originality_score']:.1f}点")
            print(f"グレード: {result['originality_grade']}")
            print(f"改善が適用されました: {'はい' if result['improvement_applied'] else 'いいえ'}")
            
            # 7. 類似性チェック結果
            print(f"\n🔍 類似性チェック結果:")
            similarity_results = generator.check_similarity_with_competitors(
                sample_content, competitors
            )
            
            for i, sim_result in enumerate(similarity_results[:3], 1):
                risk_level = sim_result['risk_level']
                risk_emoji = {
                    'HIGH': '🔴',
                    'MEDIUM': '🟡', 
                    'LOW': '🟢',
                    'SAFE': '✅'
                }.get(risk_level, '❓')
                
                print(f"  {i}. {sim_result['competitor_title']}")
                print(f"     類似度: {sim_result['similarity_percentage']:.1f}% {risk_emoji} ({risk_level})")
            
            # 8. 独自視点
            print(f"\n💡 生成された独自視点:")
            for i, angle in enumerate(result['unique_angles'][:3], 1):
                print(f"  {i}. {angle.title}")
                print(f"     タイプ: {angle.angle_type}")
                print(f"     価値提案: {angle.value_proposition}")
            
            # 9. 差別化要素
            if result['differentiation_elements']:
                print(f"\n🚀 追加された差別化要素:")
                for i, element in enumerate(result['differentiation_elements'], 1):
                    print(f"  {i}. {element.title}")
                    print(f"     価値: {element.value_add}")
            
            # 10. 強化後のコンテンツ（一部）
            enhanced_content = result['enhanced_content']
            print(f"\n📝 強化後のコンテンツ (文字数: {len(enhanced_content)}文字):")
            print(enhanced_content[:400] + "...")
            
            # 11. 推奨アクション
            print(f"\n💡 推奨アクション:")
            if result['originality_score'] >= 80:
                print("  ✅ 高い独自性を持つコンテンツです。そのまま有料販売に適しています。")
            elif result['originality_score'] >= 70:
                print("  🟡 良好な独自性です。さらなる改善で価値を高められます。")
            else:
                print("  🔴 独自性の向上が必要です。追加の差別化要素を検討してください。")
            
        else:
            print(f"❌ 独自性強化に失敗しました: {result.get('error', '不明なエラー')}")
        
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()