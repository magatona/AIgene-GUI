#!/usr/bin/env python3
"""
有料コンテンツファイル管理テスト

PremiumFileManagerとPremiumContentFlowのファイル保存機能をテストする。
"""

import os
import sys
import json
import tempfile
import shutil
from pathlib import Path
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.utils.premium_file_manager import PremiumFileManager


def test_premium_file_manager():
    """PremiumFileManagerの基本機能テスト"""
    print("🧪 PremiumFileManagerの基本機能テストを開始...")
    
    try:
        # 一時ディレクトリでテスト
        with tempfile.TemporaryDirectory() as temp_dir:
            # テスト用ファイルマネージャー
            file_manager = PremiumFileManager(base_output_dir=temp_dir)
            
            # テスト用データ
            test_result = {
                'title': 'AIを活用したブログ記事作成の効率化術',
                'content': 'これはテスト用の有料コンテンツです。' * 200,  # 約3000文字
                'platform': 'note',
                'provider': 'gemini',
                'quality_assessment': create_mock_quality_assessment(),
                'price_recommendation': create_mock_price_recommendation(),
                'marketing_assistance': create_mock_marketing_assistance(),
                'platform_optimization': create_mock_platform_optimization()
            }
            
            print("📁 ディレクトリ構造テスト...")
            # ディレクトリが正しく作成されているかテスト
            expected_dirs = ["content", "reports", "marketing", "platform_optimized", "archives"]
            for dir_name in expected_dirs:
                dir_path = Path(temp_dir) / dir_name
                assert dir_path.exists(), f"ディレクトリが作成されていません: {dir_name}"
            print("✅ ディレクトリ構造テスト成功")
            
            print("📄 メインコンテンツ保存テスト...")
            # メインコンテンツ保存テスト
            main_path = file_manager.save_main_content(test_result)
            assert main_path.exists(), "メインコンテンツファイルが作成されていません"
            
            # ファイル内容確認
            with open(main_path, 'r', encoding='utf-8') as f:
                content = f.read()
                assert test_result['title'] in content, "タイトルが含まれていません"
                assert test_result['content'] in content, "コンテンツが含まれていません"
            print("✅ メインコンテンツ保存テスト成功")
            
            print("📊 詳細レポート保存テスト...")
            # 詳細レポート保存テスト
            report_path = file_manager.save_detailed_report(test_result)
            assert report_path.exists(), "詳細レポートファイルが作成されていません"
            
            # JSON形式確認
            with open(report_path, 'r', encoding='utf-8') as f:
                report_data = json.load(f)
                assert 'metadata' in report_data, "メタデータが含まれていません"
                assert 'quality_assessment' in report_data, "品質評価が含まれていません"
            print("✅ 詳細レポート保存テスト成功")
            
            print("📈 マーケティング素材保存テスト...")
            # マーケティング素材保存テスト
            marketing_path = file_manager.save_marketing_materials(test_result)
            assert marketing_path.exists(), "マーケティング素材ファイルが作成されていません"
            
            # Markdown形式確認
            with open(marketing_path, 'r', encoding='utf-8') as f:
                marketing_content = f.read()
                assert "マーケティングコピー" in marketing_content, "マーケティングコピーが含まれていません"
                assert "SNS投稿コンテンツ" in marketing_content, "SNS投稿コンテンツが含まれていません"
            print("✅ マーケティング素材保存テスト成功")
            
            print("🔧 プラットフォーム最適化版保存テスト...")
            # プラットフォーム最適化版保存テスト
            platform_path = file_manager.save_platform_optimized_content(test_result)
            assert platform_path.exists(), "プラットフォーム最適化版ファイルが作成されていません"
            print("✅ プラットフォーム最適化版保存テスト成功")
            
            print("📦 完全パッケージ保存テスト...")
            # 完全パッケージ保存テスト
            saved_files = file_manager.save_complete_package(test_result)
            assert len(saved_files) >= 4, f"保存ファイル数が不足: {len(saved_files)}"
            
            # 各ファイルの存在確認
            for file_type, file_path in saved_files.items():
                if file_path:
                    assert Path(file_path).exists(), f"ファイルが存在しません: {file_type}"
            print("✅ 完全パッケージ保存テスト成功")
            
            print("📊 ストレージ統計テスト...")
            # ストレージ統計テスト
            stats = file_manager.get_storage_stats()
            assert 'total_files' in stats, "統計にファイル数が含まれていません"
            assert stats['total_files'] > 0, "ファイル数が0です"
            print(f"  総ファイル数: {stats['total_files']}")
            print(f"  総サイズ: {stats['total_size_mb']:.2f} MB")
            print("✅ ストレージ統計テスト成功")
            
        print("🎉 PremiumFileManagerの全テストが成功しました！")
        return True
        
    except Exception as e:
        print(f"❌ PremiumFileManagerテストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_premium_content_flow_integration():
    """PremiumContentFlowとの統合テスト"""
    print("\n🧪 PremiumContentFlow統合テストを開始...")
    
    try:
        from src.flows.premium_content_flow import PremiumContentFlow
        
        # 一時ディレクトリでテスト
        with tempfile.TemporaryDirectory() as temp_dir:
            # テスト用フロー（実際の生成は行わない）
            flow = PremiumContentFlow(provider="gemini", platform="note")
            
            # ファイルマネージャーを一時ディレクトリに設定
            flow.file_manager = PremiumFileManager(base_output_dir=temp_dir)
            
            # モックの結果データ
            mock_result = {
                'title': 'テスト有料コンテンツ',
                'content': 'これはテスト用の有料コンテンツです。' * 150,
                'platform': 'note',
                'provider': 'gemini',
                'quality_assessment': create_mock_quality_assessment(),
                'price_recommendation': create_mock_price_recommendation(),
                'marketing_assistance': create_mock_marketing_assistance(),
                'platform_optimization': create_mock_platform_optimization()
            }
            
            print("💾 フロー統合ファイル保存テスト...")
            # ファイル保存機能のテスト
            saved_files = flow._save_complete_package(mock_result)
            
            assert isinstance(saved_files, dict), "保存結果が辞書形式ではありません"
            assert len(saved_files) > 0, "保存されたファイルがありません"
            
            # ファイルの存在確認
            for file_type, file_path in saved_files.items():
                if file_path and file_path != "error":
                    assert Path(file_path).exists(), f"ファイルが存在しません: {file_type}"
            
            print("✅ フロー統合ファイル保存テスト成功")
            
            print("🔍 キーワード抽出テスト...")
            # キーワード抽出のテスト
            test_content = """
# AIを活用したブログ記事作成術

## 効率化の基本原理

### 自動化ツールの活用

## 実践的な手順
"""
            keywords = flow._extract_keywords_from_content(test_content)
            assert isinstance(keywords, list), "キーワードがリスト形式ではありません"
            assert len(keywords) > 0, "キーワードが抽出されていません"
            print(f"  抽出されたキーワード: {keywords}")
            print("✅ キーワード抽出テスト成功")
            
            print("📈 フォールバックマーケティングデータテスト...")
            # フォールバックマーケティングデータのテスト
            fallback_data = flow._create_fallback_marketing_data("テストタイトル", 500, "note")
            assert 'target_audience' in fallback_data, "ターゲット読者層が含まれていません"
            assert 'marketing_copy' in fallback_data, "マーケティングコピーが含まれていません"
            print("✅ フォールバックマーケティングデータテスト成功")
            
        print("🎉 PremiumContentFlow統合テストが成功しました！")
        return True
        
    except Exception as e:
        print(f"❌ PremiumContentFlow統合テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_file_naming_and_organization():
    """ファイル命名と整理のテスト"""
    print("\n🧪 ファイル命名と整理テストを開始...")
    
    try:
        with tempfile.TemporaryDirectory() as temp_dir:
            file_manager = PremiumFileManager(base_output_dir=temp_dir)
            
            print("📝 ファイル名生成テスト...")
            # ファイル名生成のテスト
            test_cases = [
                ("AIを活用したブログ記事作成術", "content", "note", "md"),
                ("プログラミング初心者向けガイド", "report", None, "json"),
                ("マーケティング戦略の基本", "marketing", "coconala", "md")
            ]
            
            for title, content_type, platform, extension in test_cases:
                filename = file_manager.generate_filename(title, content_type, platform, extension)
                
                # ファイル名の検証
                assert filename.endswith(f".{extension}"), f"拡張子が正しくありません: {filename}"
                assert len(filename) < 255, f"ファイル名が長すぎます: {filename}"
                
                # 無効な文字が含まれていないことを確認
                invalid_chars = ['<', '>', ':', '"', '|', '?', '*']
                for char in invalid_chars:
                    assert char not in filename, f"無効な文字が含まれています: {char} in {filename}"
                
                print(f"  ✅ {filename}")
            
            print("✅ ファイル名生成テスト成功")
            
            print("📁 ディレクトリ整理テスト...")
            # 複数のファイルを作成してディレクトリ整理をテスト
            test_results = []
            for i in range(3):
                result = {
                    'title': f'テストコンテンツ{i+1}',
                    'content': f'これはテスト{i+1}の内容です。' * 100,
                    'platform': ['note', 'coconala', 'brain'][i],
                    'provider': 'gemini'
                }
                test_results.append(result)
            
            # 各結果を保存
            for result in test_results:
                file_manager.save_main_content(result)
            
            # ディレクトリ内のファイル数を確認
            content_dir = Path(temp_dir) / "content"
            files = list(content_dir.glob("*.md"))
            assert len(files) == 3, f"期待されるファイル数と異なります: {len(files)}"
            
            print("✅ ディレクトリ整理テスト成功")
            
        print("🎉 ファイル命名と整理テストが成功しました！")
        return True
        
    except Exception as e:
        print(f"❌ ファイル命名と整理テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def create_mock_quality_assessment():
    """モックの品質評価を作成"""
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


def create_mock_price_recommendation():
    """モックの価格推奨を作成"""
    return {
        'recommended_price': 500,
        'price_range': [400, 600],
        'confidence': 0.85,
        'reasoning': 'テスト用の価格推奨'
    }


def create_mock_marketing_assistance():
    """モックのマーケティング支援を作成"""
    class MockMarketingCopy:
        def __init__(self):
            self.headline = 'テストキャッチコピー'
            self.subheadline = 'テストサブコピー'
            self.value_proposition = 'テスト価値提案'
            self.benefits = ['ベネフィット1', 'ベネフィット2']
            self.social_proof = ['証明1', '証明2']
            self.call_to_action = 'テスト行動喚起'
            self.guarantee = 'テスト保証'
    
    class MockSocialMediaContent:
        def __init__(self, platform):
            self.platform = platform
            self.posting_time = '平日 12:00'
            self.hashtags = ['#テスト', '#有料コンテンツ']
            self.post_text = 'テスト投稿文'
            self.image_suggestions = ['画像1', '画像2']
    
    class MockMarketingStrategy:
        def __init__(self):
            self.positioning = 'テストポジショニング'
            self.pricing_strategy = 'テスト価格戦略'
            self.distribution_channels = ['note', 'twitter']
            self.promotion_tactics = ['戦術1', '戦術2']
            self.success_metrics = ['指標1', '指標2']
    
    class MockMarketingAssistance:
        def __init__(self):
            self.marketing_copy = MockMarketingCopy()
            self.social_media_content = [
                MockSocialMediaContent('twitter'),
                MockSocialMediaContent('instagram')
            ]
            self.marketing_strategy = MockMarketingStrategy()
            self.competitive_analysis = {
                'price_comparison': {
                    'your_price': 500,
                    'market_average': 400,
                    'price_position': '高い'
                },
                'differentiation_opportunities': ['機会1', '機会2'],
                'competitive_advantages': ['優位性1', '優位性2']
            }
            self.recommendations = ['推奨1', '推奨2']
    
    return MockMarketingAssistance()


def create_mock_platform_optimization():
    """モックのプラットフォーム最適化を作成"""
    class MockOptimizedContent:
        def __init__(self):
            self.title = 'テスト最適化タイトル'
            self.content = 'これはテスト用の最適化コンテンツです。' * 100
        
        def __str__(self):
            return self.content
    
    class MockPlatformOptimization:
        def __init__(self):
            self.platform = 'note'
            self.optimization_score = 90
            self.optimized_content = MockOptimizedContent()
            self.optimizations_applied = ['最適化1', '最適化2']
    
    return MockPlatformOptimization()


if __name__ == "__main__":
    print("🚀 有料コンテンツファイル管理テストスイートを開始...")
    
    test_results = []
    
    # 各テストを実行
    test_results.append(("PremiumFileManager基本機能", test_premium_file_manager()))
    test_results.append(("PremiumContentFlow統合", test_premium_content_flow_integration()))
    test_results.append(("ファイル命名と整理", test_file_naming_and_organization()))
    
    # 結果サマリー
    print("\n" + "="*70)
    print("🎉 テスト結果サマリー")
    print("="*70)
    
    passed_tests = sum(1 for _, result in test_results if result)
    total_tests = len(test_results)
    
    for test_name, result in test_results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\n📊 テスト成功率: {passed_tests}/{total_tests} ({passed_tests/total_tests*100:.1f}%)")
    
    if passed_tests == total_tests:
        print("\n🎉 すべてのファイル管理テストが正常に完了しました！")
        print("\n💡 実装完了機能:")
        print("✅ 有料コンテンツ専用ディレクトリ構造")
        print("✅ メインコンテンツ保存（Markdown）")
        print("✅ 詳細レポート保存（JSON）")
        print("✅ マーケティング素材保存（Markdown）")
        print("✅ プラットフォーム最適化版保存")
        print("✅ 完全パッケージ一括保存")
        print("✅ ファイル命名規則")
        print("✅ ストレージ統計機能")
        
        print("\n🔧 ファイル管理機能:")
        print("• 自動ディレクトリ作成")
        print("• 安全なファイル名生成")
        print("• メタデータ付きファイル保存")
        print("• プラットフォーム別整理")
        print("• アーカイブ機能")
        print("• 統計・監視機能")
    else:
        print(f"\n⚠️ {total_tests - passed_tests}件のテストが失敗しました。")
        print("エラーログを確認して修正してください。")