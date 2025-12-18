#!/usr/bin/env python3
"""
独自性・オリジナリティ強化システムのテスト
"""

import os
import sys
import logging
from typing import Dict, List, Any

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.quality.originality_enhancer import OriginalityEnhancer
from src.generators.premium_content_generator import PremiumContentGenerator

# ログ設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_similarity_check():
    """類似性チェックのテスト"""
    print("\n" + "="*50)
    print("🔍 類似性チェックテスト")
    print("="*50)
    
    try:
        enhancer = OriginalityEnhancer(provider="gemini")
        
        # テスト用コンテンツ
        test_content = """
# ブログ記事のSEO最適化完全ガイド

## はじめに
SEO最適化は現代のブログ運営において必須のスキルです。

## キーワード選定の方法
1. Google Keyword Plannerを使用する
2. 競合サイトを分析する
3. ロングテールキーワードを狙う

## タイトル最適化
- 32文字以内に収める
- キーワードを含める
- 魅力的な表現を使う
"""
        
        # テスト用競合コンテンツ
        competitors = [
            {
                'title': 'SEO対策の基本：ブログ記事を上位表示させる方法',
                'url': 'https://example.com/seo-basics',
                'snippet': 'SEO最適化の基本的な方法について解説。キーワード選定やタイトル最適化のポイントを紹介します。'
            },
            {
                'title': 'ブログSEO完全マニュアル',
                'url': 'https://example.com/blog-seo-manual',
                'snippet': 'ブログのSEO対策を徹底解説。Google Keyword Plannerの使い方から競合分析まで。'
            },
            {
                'title': '効果的なSEOライティングのコツ',
                'url': 'https://example.com/seo-writing',
                'snippet': 'SEOに効果的な記事の書き方。タイトル最適化や見出し構成のポイントを説明。'
            }
        ]
        
        # 類似性チェック実行
        similarity_results = enhancer.check_content_similarity(test_content, competitors)
        
        print(f"✅ 類似性チェック完了: {len(similarity_results)}件の競合を分析")
        
        for i, result in enumerate(similarity_results, 1):
            print(f"\n【競合 {i}】")
            print(f"タイトル: {result.competitor_title}")
            print(f"類似度: {result.similarity_score:.2f} ({result.similarity_score*100:.1f}%)")
            print(f"重複率: {result.overlap_percentage:.1f}%")
            if result.similar_sections:
                print(f"類似セクション: {len(result.similar_sections)}個")
                for section in result.similar_sections[:2]:
                    print(f"  - {section}")
        
        return True
        
    except Exception as e:
        print(f"❌ 類似性チェックテスト失敗: {e}")
        return False

def test_unique_angles_generation():
    """独自視点生成のテスト"""
    print("\n" + "="*50)
    print("💡 独自視点生成テスト")
    print("="*50)
    
    try:
        enhancer = OriginalityEnhancer(provider="gemini")
        
        topic = "ブログ記事のSEO最適化"
        
        # テスト用競合情報
        competitors = [
            {
                'title': 'SEO対策の基本ガイド',
                'url': 'https://example.com/seo-guide',
                'snippet': 'SEOの基本的な対策方法を解説'
            },
            {
                'title': 'キーワード選定のコツ',
                'url': 'https://example.com/keyword-tips',
                'snippet': '効果的なキーワード選定方法'
            }
        ]
        
        # コンテンツギャップ
        content_gaps = [
            {
                'topic': 'advanced_techniques',
                'gap_type': 'missing_angle',
                'opportunity_score': 85,
                'suggested_approach': '上級者向けの高度なテクニック'
            }
        ]
        
        # 独自視点生成
        unique_angles = enhancer.generate_unique_angles(topic, competitors, content_gaps)
        
        print(f"✅ 独自視点生成完了: {len(unique_angles)}個の視点を生成")
        
        for i, angle in enumerate(unique_angles, 1):
            print(f"\n【視点 {i}】")
            print(f"タイプ: {angle.angle_type}")
            print(f"タイトル: {angle.title}")
            print(f"説明: {angle.description}")
            print(f"実装提案: {angle.implementation_suggestion}")
            print(f"価値提案: {angle.value_proposition}")
        
        return True
        
    except Exception as e:
        print(f"❌ 独自視点生成テスト失敗: {e}")
        return False

def test_originality_scoring():
    """オリジナリティスコア算出のテスト"""
    print("\n" + "="*50)
    print("📊 オリジナリティスコア算出テスト")
    print("="*50)
    
    try:
        enhancer = OriginalityEnhancer(provider="gemini")
        
        # テスト用コンテンツ
        test_content = """
# 独自のSEO最適化手法

## 革新的なアプローチ
従来のSEO対策とは異なる、独自の視点からの最適化手法を紹介します。

## 実際の経験に基づく具体的な手順
1. 独自データ分析による競合調査
2. オリジナルツールを使った効率化
3. 実践で得た秘密のテクニック

## 他では得られない価値
- 業界インサイダーの情報
- 実際の成功事例とデータ
- 具体的な改善結果（50%向上）
"""
        
        # 類似性結果（模擬）
        from src.quality.originality_enhancer import SimilarityResult, UniqueAngle
        
        similarity_results = [
            SimilarityResult(
                competitor_title="一般的なSEO対策",
                competitor_url="https://example.com",
                similarity_score=0.3,
                similar_sections=[],
                overlap_percentage=25.0
            )
        ]
        
        # 独自視点（模擬）
        unique_angles = [
            UniqueAngle(
                angle_type="approach",
                title="データ駆動型の独自手法",
                description="独自データに基づく最適化",
                implementation_suggestion="実データを活用した分析",
                value_proposition="他にない実証済みの手法"
            )
        ]
        
        # オリジナリティスコア算出
        originality_score = enhancer.calculate_originality_score(
            test_content, similarity_results, unique_angles
        )
        
        print(f"✅ オリジナリティスコア算出完了")
        print(f"\n【スコア詳細】")
        print(f"総合スコア: {originality_score.total_score:.1f}点")
        print(f"グレード: {originality_score.grade}")
        print(f"コンテンツ独自性: {originality_score.content_uniqueness:.1f}点")
        print(f"アプローチ独自性: {originality_score.approach_originality:.1f}点")
        print(f"視点新規性: {originality_score.perspective_novelty:.1f}点")
        print(f"価値差別化: {originality_score.value_differentiation:.1f}点")
        
        return True
        
    except Exception as e:
        print(f"❌ オリジナリティスコア算出テスト失敗: {e}")
        return False

def test_differentiation_elements():
    """差別化要素追加のテスト"""
    print("\n" + "="*50)
    print("🚀 差別化要素追加テスト")
    print("="*50)
    
    try:
        enhancer = OriginalityEnhancer(provider="gemini")
        
        # テスト用コンテンツ（低オリジナリティ）
        test_content = """
# SEO対策の基本

## キーワード選定
キーワードを選ぶことが重要です。

## タイトル最適化
タイトルを最適化しましょう。
"""
        
        topic = "SEO対策"
        
        # 低いオリジナリティスコア（模擬）
        from src.quality.originality_enhancer import OriginalityScore, UniqueAngle
        
        low_originality_score = OriginalityScore(
            total_score=60.0,
            content_uniqueness=50.0,
            approach_originality=60.0,
            perspective_novelty=65.0,
            value_differentiation=65.0,
            grade='C'
        )
        
        unique_angles = [
            UniqueAngle(
                angle_type="experience",
                title="実体験に基づく手法",
                description="実際の経験から得た知見",
                implementation_suggestion="具体的な事例を追加",
                value_proposition="リアルな体験談"
            )
        ]
        
        # 差別化要素追加
        enhanced_content, differentiation_elements = enhancer.add_differentiation_elements(
            test_content, topic, low_originality_score, unique_angles
        )
        
        print(f"✅ 差別化要素追加完了")
        print(f"追加された要素数: {len(differentiation_elements)}")
        
        print(f"\n【元のコンテンツ】")
        print(test_content[:200] + "...")
        
        print(f"\n【強化後のコンテンツ】")
        print(enhanced_content[:400] + "...")
        
        print(f"\n【追加された差別化要素】")
        for i, element in enumerate(differentiation_elements, 1):
            print(f"{i}. {element.title} ({element.element_type})")
            print(f"   価値: {element.value_add}")
        
        return True
        
    except Exception as e:
        print(f"❌ 差別化要素追加テスト失敗: {e}")
        return False

def test_premium_content_integration():
    """有料コンテンツ生成器との統合テスト"""
    print("\n" + "="*50)
    print("🎯 有料コンテンツ生成器統合テスト")
    print("="*50)
    
    try:
        generator = PremiumContentGenerator(provider="gemini")
        
        # テスト用の研究データ
        research_data = {
            'competitor_analysis': [
                {
                    'title': 'SEO対策の基本ガイド',
                    'url': 'https://example.com/seo-guide',
                    'snippet': 'SEOの基本的な対策方法を詳しく解説します。キーワード選定から内部対策まで。'
                },
                {
                    'title': 'ブログSEO完全マニュアル',
                    'url': 'https://example.com/blog-seo',
                    'snippet': 'ブログのSEO最適化を徹底解説。実践的な手法を紹介。'
                }
            ],
            'content_gaps': [
                {
                    'topic': 'advanced_seo',
                    'gap_type': 'missing_angle',
                    'opportunity_score': 80,
                    'suggested_approach': '上級者向けの高度なSEO手法'
                }
            ]
        }
        
        # 独自性強化テスト
        test_content = """
# ブログSEO最適化の実践ガイド

## 基本的なSEO対策
SEO対策の基本について説明します。

## キーワード戦略
効果的なキーワード選定方法を解説します。
"""
        
        result = generator.enhance_originality(
            content=test_content,
            topic="ブログSEO最適化",
            competitors=research_data['competitor_analysis'],
            content_gaps=research_data['content_gaps']
        )
        
        if result['success']:
            print(f"✅ 統合テスト成功")
            print(f"オリジナリティスコア: {result['originality_score']:.1f}点")
            print(f"グレード: {result['originality_grade']}")
            print(f"改善適用: {'はい' if result['improvement_applied'] else 'いいえ'}")
            print(f"類似性チェック: {len(result['similarity_results'])}件")
            print(f"独自視点: {len(result['unique_angles'])}個")
            print(f"差別化要素: {len(result['differentiation_elements'])}個")
        else:
            print(f"❌ 統合テスト失敗: {result.get('error', '不明なエラー')}")
        
        return result['success']
        
    except Exception as e:
        print(f"❌ 統合テスト失敗: {e}")
        return False

def main():
    """メインテスト実行"""
    print("🧪 独自性・オリジナリティ強化システム テスト開始")
    print("="*60)
    
    tests = [
        ("類似性チェック", test_similarity_check),
        ("独自視点生成", test_unique_angles_generation),
        ("オリジナリティスコア算出", test_originality_scoring),
        ("差別化要素追加", test_differentiation_elements),
        ("有料コンテンツ生成器統合", test_premium_content_integration)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ {test_name}テスト中にエラー: {e}")
            results.append((test_name, False))
    
    # 結果サマリー
    print("\n" + "="*60)
    print("📋 テスト結果サマリー")
    print("="*60)
    
    passed = 0
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status} {test_name}")
        if success:
            passed += 1
    
    print(f"\n合計: {passed}/{len(results)} テスト成功")
    
    if passed == len(results):
        print("🎉 すべてのテストが成功しました！")
    else:
        print("⚠️ 一部のテストが失敗しました。")

if __name__ == "__main__":
    main()