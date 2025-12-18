"""
品質評価システムの使用例

QualityAssessorクラスを使用して有料コンテンツの品質を評価する例
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.quality.quality_assessor import QualityAssessor


def main():
    """品質評価システムの使用例"""
    print("🎯 品質評価システム使用例")
    print("="*50)
    
    # サンプルコンテンツ（有料記事想定）
    premium_content = """
# ChatGPTを活用した効率的なブログ運営完全ガイド

## はじめに

現代のデジタルマーケティングにおいて、ブログは重要な集客ツールです。しかし、継続的に高品質なコンテンツを作成することは多くの人にとって大きな課題となっています。

本記事では、ChatGPTを活用してブログ運営を効率化し、収益を最大化する具体的な方法を詳しく解説します。

## ChatGPTを使ったコンテンツ企画

### 1. トピック発見の自動化

ChatGPTを使用することで、以下の手順でトピックを効率的に発見できます：

1. ターゲット読者の悩みをリストアップ
2. 競合分析を実施
3. トレンドキーワードの調査
4. 独自の切り口を見つける

### 2. 記事構成の最適化

効果的な記事構成を作成するためのプロンプト例：

```
「[トピック]について、初心者向けの詳細な記事構成を作成してください。
以下の要素を含めてください：
- 問題提起
- 解決策の提示
- 具体的な手順
- 実践例
- まとめ」
```

## 実践的な活用テクニック

### ステップ1: 効率的なライティング

ChatGPTを使用した記事作成の具体的な手順：

1. **アウトライン作成** (5分)
   - 記事の骨組みを作成
   - 各セクションの要点を整理

2. **下書き生成** (15分)
   - セクションごとに内容を生成
   - 一貫性のあるトーンを維持

3. **編集・校正** (10分)
   - 人間による最終チェック
   - 独自性の追加

### ステップ2: SEO最適化

ChatGPTを活用したSEO対策：

- キーワード密度の最適化
- メタディスクリプションの生成
- 内部リンク戦略の策定
- 読みやすさの向上

## 収益化戦略

### 1. アフィリエイト記事の作成

ChatGPTを使用してアフィリエイト記事を効率的に作成する方法：

- 商品レビューの構造化
- 比較記事のテンプレート化
- 購買意欲を高める文章術

### 2. 有料コンテンツの企画

noteやBrainで販売する有料コンテンツの企画方法：

- 読者のニーズ分析
- 価格設定の戦略
- 販売ページの最適化

## 成功事例とデータ

### 事例1: 個人ブロガーAさん

- **導入前**: 月間記事数 4本、PV数 1万
- **導入後**: 月間記事数 12本、PV数 5万
- **収益**: 月収 5万円から 20万円に増加

### 事例2: 企業ブログBさん

- **効果**: コンテンツ作成時間を70%短縮
- **結果**: リード獲得数が3倍に増加
- **ROI**: 投資対効果 500%を達成

## 注意点とベストプラクティス

### やってはいけないこと

1. **完全にAIに依存する**
   - 人間の視点と経験が重要
   - 独自性の確保が必要

2. **事実確認を怠る**
   - 情報の正確性を必ず確認
   - 信頼できる情報源を参照

3. **読者目線を忘れる**
   - 読者の悩みに焦点を当てる
   - 価値提供を最優先にする

### 推奨される方法

1. **AIと人間の協働**
   - AIは効率化ツールとして活用
   - 最終的な判断は人間が行う

2. **継続的な改善**
   - データ分析による最適化
   - 読者フィードバックの活用

3. **品質管理の徹底**
   - 定期的な品質チェック
   - 競合との差別化

## 具体的なプロンプト集

### コンテンツ企画用プロンプト

```
「[業界]の初心者が抱える主要な課題を5つ挙げ、それぞれに対する解決策を含む記事タイトルを提案してください。」
```

### SEO最適化用プロンプト

```
「[キーワード]をメインキーワードとして、検索意図を満たす2000文字の記事を作成してください。自然な形でキーワードを配置し、読みやすい構成にしてください。」
```

### 収益化用プロンプト

```
「[商品名]のレビュー記事を作成してください。メリット・デメリットを客観的に評価し、どのような人におすすめかを明確にしてください。」
```

## まとめ

ChatGPTを活用したブログ運営は、効率性と品質の両立を可能にします。重要なのは、AIを単なるツールとして捉え、人間の創造性と組み合わせることです。

今すぐ実践できるアクション：

1. **無料のChatGPTアカウントを作成**
2. **既存記事の改善に活用**
3. **新しいコンテンツ企画を立案**
4. **継続的な改善サイクルを構築**

本ガイドを参考に、あなたのブログ運営を次のレベルに引き上げてください。継続的な実践と改善により、必ず成果を実感できるはずです。
"""
    
    # 品質評価システムの初期化
    assessor = QualityAssessor(use_ai_evaluation=False)  # テスト用にAI評価無効
    
    # 品質評価の実行
    print("📊 有料コンテンツの品質評価を実行...")
    result = assessor.assess_content_quality(
        content=premium_content,
        topic="ChatGPTを活用したブログ運営",
        content_type="premium"
    )
    
    # 結果の表示
    print("\n" + "="*60)
    print("📈 品質評価結果")
    print("="*60)
    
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
    
    # 改善提案の表示
    if result.improvement_suggestions:
        print(f"\n💡 改善提案 ({len(result.improvement_suggestions)}件):")
        for i, suggestion in enumerate(result.improvement_suggestions, 1):
            print(f"{i}. [{suggestion.priority.upper()}] {suggestion.category}")
            print(f"   {suggestion.suggestion}")
            print(f"   期待効果: +{suggestion.expected_impact}点\n")
    else:
        print("\n✅ 改善提案なし - 高品質なコンテンツです！")
    
    # 価格推奨の例（簡易版）
    print("💰 価格推奨:")
    if quality_score.total >= 90:
        recommended_price = "800-1000円"
        print(f"   推奨価格: {recommended_price} (プレミアム品質)")
    elif quality_score.total >= 80:
        recommended_price = "500-800円"
        print(f"   推奨価格: {recommended_price} (高品質)")
    elif quality_score.total >= 70:
        recommended_price = "300-500円"
        print(f"   推奨価格: {recommended_price} (標準品質)")
    else:
        recommended_price = "100-300円"
        print(f"   推奨価格: {recommended_price} (要改善)")
    
    # 品質基準チェック
    print(f"\n🎯 品質基準チェック:")
    if quality_score.total >= 80:
        print("✅ 有料コンテンツ基準をクリア (80点以上)")
    else:
        print("⚠️ 品質改善が必要 (80点未満)")
    
    if quality_score.details['word_count'] >= 3000:
        print("✅ 文字数基準をクリア (3000文字以上)")
    else:
        print("⚠️ 文字数不足 (3000文字未満)")
    
    # レポート出力
    output_dir = "examples/output"
    os.makedirs(output_dir, exist_ok=True)
    
    report_path = os.path.join(output_dir, "premium_content_quality_report.json")
    assessor.export_quality_report(result, report_path)
    
    print(f"\n📄 詳細レポートを出力: {report_path}")
    
    return result


if __name__ == "__main__":
    main()