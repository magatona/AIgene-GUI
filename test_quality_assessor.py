"""
品質評価・スコアリングシステムのテスト

QualityAssessorクラスの機能をテストする。
"""

import os
import sys
import json
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.quality.quality_assessor import QualityAssessor, QualityScore, ImprovementSuggestion


def test_quality_assessor():
    """品質評価システムの基本テスト"""
    print("🧪 品質評価システムのテストを開始...")
    
    # テスト用コンテンツ
    test_content = """
# AIを活用した効率的なブログ運営術

## はじめに

現代のデジタル時代において、ブログ運営は個人や企業にとって重要なマーケティング手段となっています。しかし、継続的に高品質なコンテンツを作成することは多くの人にとって大きな課題です。

## AIツールの選び方

### 1. 目的に応じたツール選択

ブログ運営でAIを活用する際は、以下の目的を明確にしましょう：

- コンテンツ生成の効率化
- SEO最適化
- 読者エンゲージメントの向上
- 運営業務の自動化

### 2. 具体的なツール紹介

#### ChatGPT
- 記事のアイデア出し
- 構成案の作成
- 文章の校正・改善

#### Canva AI
- アイキャッチ画像の自動生成
- SNS投稿用画像の作成

## 実践的な活用方法

### ステップ1: コンテンツ企画
1. AIにトピックのアイデアを相談
2. ターゲット読者を明確化
3. 競合分析を実施
4. 独自の切り口を見つける

### ステップ2: 記事作成
1. 構成案をAIと共同作成
2. 各セクションの下書きを生成
3. 人間による編集・校正
4. 最終チェック

### ステップ3: 公開・分析
1. SEO最適化の確認
2. SNSでの拡散戦略
3. アクセス解析
4. 改善点の洗い出し

## 成功事例

### 事例1: 個人ブロガーAさん
- 月間記事数: 4本 → 12本に増加
- 作成時間: 1記事8時間 → 3時間に短縮
- PV数: 月間1万 → 5万に成長

### 事例2: 企業ブログBさん
- コンテンツ品質の向上
- SEOランキングの改善
- リード獲得数の増加

## 注意点とベストプラクティス

### やってはいけないこと
- AIに完全依存する
- 事実確認を怠る
- 読者目線を忘れる

### 推奨される方法
- AIと人間の協働
- 定期的な品質チェック
- 読者フィードバックの活用

## まとめ

AIを活用したブログ運営は、効率性と品質の両立を可能にします。重要なのは、AIを単なるツールとして捉え、人間の創造性と組み合わせることです。

今すぐ始められるアクション：
1. 無料のAIツールを試してみる
2. 既存記事の改善に活用する
3. 読者の反応を観察する
4. 継続的に改善を重ねる
"""
    
    # QualityAssessorのインスタンス作成（AI評価無効でテスト）
    assessor = QualityAssessor(use_ai_evaluation=False)
    
    # 品質評価実行
    print("\n📊 品質評価を実行中...")
    result = assessor.assess_content_quality(
        content=test_content,
        topic="AIを活用したブログ運営",
        content_type="premium"
    )
    
    # 結果表示
    print("\n" + "="*50)
    print("📈 品質評価結果")
    print("="*50)
    
    quality_score = result.quality_score
    print(f"🏆 総合スコア: {quality_score.total}点 (グレード: {quality_score.grade})")
    print(f"📊 正確性: {quality_score.accuracy}点")
    print(f"🛠️ 実用性: {quality_score.practicality}点")
    print(f"💡 独自性: {quality_score.originality}点")
    print(f"📝 構造: {quality_score.structure}点")
    print(f"💰 価値: {quality_score.value}点")
    
    print(f"\n📏 コンテンツ詳細:")
    print(f"- 文字数: {quality_score.details['word_count']}文字")
    print(f"- セクション数: {quality_score.details['section_count']}")
    print(f"- 実践的要素: {quality_score.details['practical_elements']}")
    
    # 改善提案表示
    if result.improvement_suggestions:
        print(f"\n💡 改善提案 ({len(result.improvement_suggestions)}件):")
        for i, suggestion in enumerate(result.improvement_suggestions, 1):
            print(f"{i}. [{suggestion.priority.upper()}] {suggestion.category}")
            print(f"   {suggestion.suggestion}")
            print(f"   期待効果: +{suggestion.expected_impact}点\n")
    else:
        print("\n✅ 改善提案なし - 高品質なコンテンツです！")
    
    # レポート出力テスト
    output_dir = "test_output"
    os.makedirs(output_dir, exist_ok=True)
    
    report_path = os.path.join(output_dir, "quality_assessment_report.json")
    assessor.export_quality_report(result, report_path)
    
    print(f"📄 品質レポートを出力: {report_path}")
    
    # 品質基準チェック
    print(f"\n🎯 品質基準チェック:")
    if quality_score.total >= 80:
        print("✅ 高品質基準をクリア (80点以上)")
    else:
        print("⚠️ 品質改善が必要 (80点未満)")
    
    if quality_score.details['word_count'] >= 3000:
        print("✅ 文字数基準をクリア (3000文字以上)")
    else:
        print("⚠️ 文字数不足 (3000文字未満)")
    
    return result


def test_edge_cases():
    """エッジケースのテスト"""
    print("\n🧪 エッジケースのテスト...")
    
    assessor = QualityAssessor(use_ai_evaluation=False)
    
    # 短いコンテンツ
    short_content = "これは短いテストコンテンツです。"
    result = assessor.assess_content_quality(short_content, "テスト")
    
    print(f"短いコンテンツ評価: {result.quality_score.total}点")
    print(f"改善提案数: {len(result.improvement_suggestions)}")
    
    # 空のコンテンツ
    empty_content = ""
    try:
        result = assessor.assess_content_quality(empty_content, "空テスト")
        print(f"空コンテンツ評価: {result.quality_score.total}点")
    except Exception as e:
        print(f"空コンテンツでエラー: {e}")


def main():
    """メイン実行関数"""
    print("🚀 品質評価・スコアリングシステム テスト開始")
    print("="*60)
    
    try:
        # 基本テスト
        result = test_quality_assessor()
        
        # エッジケーステスト
        test_edge_cases()
        
        print("\n" + "="*60)
        print("✅ すべてのテストが完了しました！")
        
        return result
        
    except Exception as e:
        print(f"\n❌ テスト中にエラーが発生: {e}")
        import traceback
        traceback.print_exc()
        return None


if __name__ == "__main__":
    main()