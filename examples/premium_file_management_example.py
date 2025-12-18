#!/usr/bin/env python3
"""
有料コンテンツファイル管理使用例

PremiumFileManagerの実践的な使用方法を示すサンプルコード。
"""

import os
import sys
from pathlib import Path
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.utils.premium_file_manager import PremiumFileManager


def example_basic_file_operations():
    """基本的なファイル操作の例"""
    print("📁 基本的なファイル操作の例")
    print("="*50)
    
    # ファイルマネージャーの初期化
    file_manager = PremiumFileManager()
    
    # サンプルの有料コンテンツ結果
    sample_result = {
        'title': 'AIを活用したブログ記事作成の効率化術',
        'content': create_sample_content(),
        'platform': 'note',
        'provider': 'gemini',
        'quality_assessment': create_sample_quality_assessment(),
        'price_recommendation': create_sample_price_recommendation(),
        'marketing_assistance': create_sample_marketing_assistance(),
        'platform_optimization': create_sample_platform_optimization()
    }
    
    print("💾 メインコンテンツを保存...")
    main_path = file_manager.save_main_content(sample_result)
    print(f"  保存先: {main_path}")
    
    print("📊 詳細レポートを保存...")
    report_path = file_manager.save_detailed_report(sample_result)
    print(f"  保存先: {report_path}")
    
    print("📈 マーケティング素材を保存...")
    marketing_path = file_manager.save_marketing_materials(sample_result)
    print(f"  保存先: {marketing_path}")
    
    print("🔧 プラットフォーム最適化版を保存...")
    platform_path = file_manager.save_platform_optimized_content(sample_result)
    print(f"  保存先: {platform_path}")
    
    print("\n✅ 基本的なファイル操作完了")


def example_complete_package_save():
    """完全パッケージ保存の例"""
    print("\n📦 完全パッケージ保存の例")
    print("="*50)
    
    file_manager = PremiumFileManager()
    
    # 複数のプラットフォーム向けコンテンツ
    platforms = ['note', 'coconala', 'brain']
    
    for platform in platforms:
        print(f"\n🎯 {platform}向けコンテンツを保存中...")
        
        result = {
            'title': f'{platform}向け有料コンテンツサンプル',
            'content': create_sample_content(),
            'platform': platform,
            'provider': 'gemini',
            'quality_assessment': create_sample_quality_assessment(),
            'price_recommendation': create_sample_price_recommendation(),
            'marketing_assistance': create_sample_marketing_assistance(),
            'platform_optimization': create_sample_platform_optimization()
        }
        
        # 完全パッケージ保存
        saved_files = file_manager.save_complete_package(result)
        
        print(f"  保存されたファイル数: {len(saved_files)}")
        for file_type, file_path in saved_files.items():
            if file_path:
                print(f"    {file_type}: {Path(file_path).name}")
    
    print("\n✅ 完全パッケージ保存完了")


def example_storage_management():
    """ストレージ管理の例"""
    print("\n📊 ストレージ管理の例")
    print("="*50)
    
    file_manager = PremiumFileManager()
    
    # ストレージ統計の取得
    print("📈 現在のストレージ統計:")
    stats = file_manager.get_storage_stats()
    
    print(f"  総ファイル数: {stats['total_files']}")
    print(f"  総サイズ: {stats['total_size_mb']:.2f} MB")
    
    print("\n📁 ディレクトリ別統計:")
    for dir_type, dir_stats in stats['by_type'].items():
        print(f"  {dir_type}: {dir_stats['files']}ファイル ({dir_stats['size_mb']:.2f} MB)")
    
    # アーカイブ機能のデモ（実際には実行しない）
    print("\n📦 アーカイブ機能:")
    print("  30日以上古いファイルをアーカイブできます")
    print("  file_manager.archive_old_files(days_old=30)")
    
    print("\n✅ ストレージ管理完了")


def example_file_naming_strategies():
    """ファイル命名戦略の例"""
    print("\n📝 ファイル命名戦略の例")
    print("="*50)
    
    file_manager = PremiumFileManager()
    
    # 様々なファイル名生成パターン
    test_cases = [
        {
            'title': 'AIを活用したブログ記事作成術',
            'content_type': 'content',
            'platform': 'note',
            'extension': 'md'
        },
        {
            'title': 'プログラミング初心者向け完全ガイド',
            'content_type': 'report',
            'platform': None,
            'extension': 'json'
        },
        {
            'title': 'マーケティング戦略の基本と応用',
            'content_type': 'marketing',
            'platform': 'coconala',
            'extension': 'md'
        },
        {
            'title': '副業で月10万円稼ぐ実践的手法',
            'content_type': 'brain_optimized',
            'platform': 'brain',
            'extension': 'md'
        }
    ]
    
    print("🏷️ 生成されるファイル名の例:")
    for case in test_cases:
        filename = file_manager.generate_filename(
            case['title'],
            case['content_type'],
            case['platform'],
            case['extension']
        )
        print(f"  {case['title'][:20]}... → {filename}")
    
    print("\n💡 ファイル命名のルール:")
    print("  • タイムスタンプ + タイトル + プラットフォーム + タイプ")
    print("  • 無効な文字は自動的に除去")
    print("  • 長すぎるタイトルは30文字で切り詰め")
    print("  • 重複を避けるためのタイムスタンプ付与")
    
    print("\n✅ ファイル命名戦略完了")


def example_directory_structure():
    """ディレクトリ構造の例"""
    print("\n📁 ディレクトリ構造の例")
    print("="*50)
    
    print("🏗️ 有料コンテンツディレクトリ構造:")
    print("""
output/premium_content/
├── content/                    # メインコンテンツ（Markdown）
│   ├── 20241015_120000_AIブログ術_note.md
│   ├── 20241015_120100_プログラミング入門_coconala.md
│   └── 20241015_120200_副業ガイド_brain.md
├── reports/                    # 詳細レポート（JSON）
│   ├── 20241015_120000_AIブログ術_report.json
│   ├── 20241015_120100_プログラミング入門_report.json
│   └── 20241015_120200_副業ガイド_report.json
├── marketing/                  # マーケティング素材（Markdown）
│   ├── 20241015_120000_AIブログ術_marketing.md
│   ├── 20241015_120100_プログラミング入門_marketing.md
│   └── 20241015_120200_副業ガイド_marketing.md
├── platform_optimized/         # プラットフォーム最適化版
│   ├── 20241015_120000_AIブログ術_note_optimized.md
│   ├── 20241015_120100_プログラミング入門_coconala_optimized.md
│   └── 20241015_120200_副業ガイド_brain_optimized.md
└── archives/                   # アーカイブ（古いファイル）
    ├── content/
    ├── reports/
    ├── marketing/
    └── platform_optimized/
""")
    
    print("💡 ディレクトリの役割:")
    print("  • content: 販売用メインコンテンツ")
    print("  • reports: 品質・価格・マーケティング分析")
    print("  • marketing: SNS投稿・キャッチコピー等")
    print("  • platform_optimized: 各プラットフォーム向け最適化版")
    print("  • archives: 古いファイルの保管場所")
    
    print("\n✅ ディレクトリ構造説明完了")


def example_integration_with_premium_flow():
    """PremiumContentFlowとの統合例"""
    print("\n🔄 PremiumContentFlowとの統合例")
    print("="*50)
    
    print("🚀 有料コンテンツ生成から保存までの流れ:")
    print("""
1. PremiumContentFlow.run_premium_flow(topic)
   ↓
2. 有料コンテンツ生成
   ↓
3. 品質評価・価格推奨・マーケティング支援
   ↓
4. PremiumFileManager.save_complete_package(result)
   ↓
5. 以下のファイルが自動生成:
   • メインコンテンツ（販売用）
   • 詳細レポート（分析結果）
   • マーケティング素材（プロモーション用）
   • プラットフォーム最適化版
   • パッケージサマリー
""")
    
    print("💡 統合のメリット:")
    print("  • 自動的なファイル整理")
    print("  • 一貫したファイル命名")
    print("  • メタデータ付きファイル保存")
    print("  • プラットフォーム別最適化")
    print("  • 包括的なレポート生成")
    
    print("\n🔧 実際の使用方法:")
    print("""
from src.flows.premium_content_flow import PremiumContentFlow

# フロー初期化
flow = PremiumContentFlow(provider="gemini", platform="note")

# 有料コンテンツ生成（ファイル保存も自動実行）
result = flow.run_premium_flow("AIを活用したブログ記事作成術")

# 保存されたファイルパスを確認
if result['success']:
    saved_files = result['saved_files']
    for file_type, file_path in saved_files.items():
        print(f"{file_type}: {file_path}")
""")
    
    print("\n✅ 統合例説明完了")


def create_sample_content():
    """サンプルコンテンツを作成"""
    return """
# AIを活用したブログ記事作成の効率化術

## はじめに

現代のコンテンツマーケティングにおいて、質の高いブログ記事を効率的に作成することは重要な課題です。
本記事では、AI技術を活用して、従来の10倍の速度で高品質な記事を作成する具体的な手法を解説します。

## AI記事作成の基本原理

最新のGPT-4やClaude 3.5 Sonnetなどの大規模言語モデルは、人間レベルの文章生成能力を持っています。
これらのAIを効果的に活用するためには、以下の要素が重要です：

### 適切なプロンプト設計

効果的なプロンプトの構成要素：
- 明確な指示
- 具体的な例示
- 期待する出力形式の指定
- 制約条件の明示

### コンテキストの最適化

AIに与える情報の質と量を最適化することで、より精度の高い出力を得ることができます。

## 実践的な活用事例

私が運営するテクノロジーブログでは、AI活用により記事作成時間を80%短縮しました。

### 具体的な成果

- 従来: 1記事あたり8時間 → AI活用後: 1.5時間
- 月間記事数: 4記事 → 20記事
- PV数: 月間10,000 → 月間50,000

## まとめ

AI を活用した記事作成は、適切な手法と継続的な改善により、大幅な効率化と品質向上を実現できます。
本記事で紹介した手法を実践することで、あなたも短期間で高品質なコンテンツを量産できるようになるでしょう。
""" * 2  # 文字数を増やすために2倍


def create_sample_quality_assessment():
    """サンプル品質評価を作成"""
    class MockQualityScore:
        def __init__(self):
            self.total = 85
            self.grade = 'A'
            self.accuracy = 90
            self.practicality = 85
            self.originality = 80
            self.structure = 85
            self.value = 85
    
    class MockQualityAssessment:
        def __init__(self):
            self.quality_score = MockQualityScore()
    
    return MockQualityAssessment()


def create_sample_price_recommendation():
    """サンプル価格推奨を作成"""
    return {
        'recommended_price': 500,
        'price_range': [400, 600],
        'confidence': 0.85,
        'reasoning': '高品質なコンテンツで実用性が高いため、中価格帯を推奨'
    }


def create_sample_marketing_assistance():
    """サンプルマーケティング支援を作成"""
    class MockMarketingCopy:
        def __init__(self):
            self.headline = '【実践的】AIを活用したブログ記事作成の効率化術で理想の結果を手に入れる'
            self.subheadline = '時間不足を解決し、作業効率の向上を実現する具体的な方法をお教えします'
            self.value_proposition = '実践的で即効性があり、確実に成果につながる学習内容'
            self.benefits = ['時間効率化', '作業の簡素化', '専門スキル習得']
            self.social_proof = ['実践者の90%が効果を実感', '多数の成功事例が報告されている']
            self.call_to_action = '今すぐ500円で実践的なスキルを身につける'
            self.guarantee = '内容にご満足いただけない場合は、購入後7日以内であれば返金対応いたします。'
    
    class MockSocialMediaContent:
        def __init__(self, platform):
            self.platform = platform
            self.posting_time = '平日 12:00, 18:00-20:00'
            self.hashtags = ['#ノウハウ', '#スキルアップ', '#学習', '#AI活用', '#効率化']
            self.post_text = f'🔥 【実践的】AIを活用したブログ記事作成の効率化術で理想の結果を手に入れる\n実践的で即効性があり、確実に成果につながる学習内容\n#{platform} #スキルアップ #学習'
            self.image_suggestions = ['シンプルなテキスト画像', '統計データのグラフ', '要点をまとめたリスト画像']
    
    class MockMarketingStrategy:
        def __init__(self):
            self.positioning = '実践的で即効性があり、確実に成果につながる学習コンテンツ'
            self.pricing_strategy = 'バリュー価格戦略 - 品質と価格のバランスを重視し、幅広い顧客層にアピール'
            self.distribution_channels = ['note', 'youtube', 'twitter', 'instagram']
            self.promotion_tactics = ['SNSでの積極的な情報発信', 'お客様の声・レビューの活用', '期間限定キャンペーンの実施']
            self.success_metrics = ['売上高', '購入者数', 'コンバージョン率', '顧客満足度']
    
    class MockMarketingAssistance:
        def __init__(self):
            self.marketing_copy = MockMarketingCopy()
            self.social_media_content = [
                MockSocialMediaContent('twitter'),
                MockSocialMediaContent('instagram'),
                MockSocialMediaContent('youtube')
            ]
            self.marketing_strategy = MockMarketingStrategy()
            self.competitive_analysis = {
                'price_comparison': {
                    'your_price': 500,
                    'market_average': 400,
                    'price_position': '高い'
                },
                'differentiation_opportunities': ['より具体的な実践例の提供', '独自の視点・切り口の強化'],
                'competitive_advantages': ['実践的な内容', '分かりやすい説明']
            }
            self.recommendations = ['より多くの配信チャネルの活用を推奨', '社会的証明の強化（実績・評価の追加）を推奨']
    
    return MockMarketingAssistance()


def create_sample_platform_optimization():
    """サンプルプラットフォーム最適化を作成"""
    class MockOptimizedContent:
        def __init__(self):
            self.title = 'AIを活用したブログ記事作成の効率化術（note最適化版）'
            self.content = create_sample_content() + '\n\n---\n\n💡 **この記事が役に立ったら、スキやフォローをお願いします！**'
    
    class MockPlatformOptimization:
        def __init__(self):
            self.platform = 'note'
            self.optimization_score = 90
            self.optimized_content = MockOptimizedContent()
            self.optimizations_applied = ['note向けMarkdown最適化', '読みやすさ向上', 'エンゲージメント要素追加']
    
    return MockPlatformOptimization()


def main():
    """メイン関数"""
    print("🚀 有料コンテンツファイル管理使用例")
    print("="*60)
    
    # 各例を実行
    example_basic_file_operations()
    example_complete_package_save()
    example_storage_management()
    example_file_naming_strategies()
    example_directory_structure()
    example_integration_with_premium_flow()
    
    print("\n" + "="*60)
    print("🎉 有料コンテンツファイル管理使用例完了")
    print("\n💡 次のステップ:")
    print("1. 実際にPremiumContentFlowを使って有料コンテンツを生成")
    print("2. 生成されたファイルを確認")
    print("3. マーケティング素材を活用して販売開始")
    print("\n📖 詳細な使用方法は各ファイルのコメントを参照してください。")


if __name__ == "__main__":
    main()