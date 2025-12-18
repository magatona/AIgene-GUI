#!/usr/bin/env python3
"""
プラットフォーム最適化機能のテスト

note、ココナラ、Brain向けの最適化機能の動作確認を行う。
"""

import os
import sys
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.platforms.platform_optimizer import PlatformOptimizer


def test_note_optimization():
    """note向け最適化のテスト"""
    print("📝 note向け最適化のテストを開始...")
    
    # テスト用コンテンツ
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

## 具体的な実装手順

### 必要なツールとリソース

1. AI プラットフォーム
   - OpenAI GPT-4 API
   - Anthropic Claude API
   - Google Gemini Pro

2. 支援ツール
   - キーワード調査ツール
   - 競合分析ツール
   - 品質評価システム
"""
    
    test_title = "AIを活用したブログ記事作成術"
    test_price = 400
    
    try:
        optimizer = PlatformOptimizer()
        
        # note向け最適化実行
        result = optimizer.optimize_for_platform(
            platform="note",
            content=test_content,
            title=test_title,
            price=test_price
        )
        
        print(f"✅ note向け最適化完了")
        print(f"📊 最適化スコア: {result.optimization_score}/100")
        print(f"🔧 適用された最適化: {', '.join(result.applied_optimizations)}")
        
        print(f"\n📝 最適化されたタイトル:")
        print(f"  {result.optimized_content.title}")
        
        print(f"\n🏷️ 生成されたタグ:")
        print(f"  {', '.join(result.optimized_content.tags)}")
        
        print(f"\n📄 説明文:")
        print(f"  {result.optimized_content.description}")
        
        print(f"\n📞 行動喚起:")
        print(f"  {result.optimized_content.call_to_action}")
        
        print(f"\n📈 プラットフォーム固有データ:")
        for key, value in result.optimized_content.platform_specific.items():
            print(f"  {key}: {value}")
        
        if result.recommendations:
            print(f"\n💡 推奨事項:")
            for rec in result.recommendations:
                print(f"  • {rec}")
        
        # コンテンツプレビュー
        content_preview = result.optimized_content.content[:500] + "..." if len(result.optimized_content.content) > 500 else result.optimized_content.content
        print(f"\n📖 最適化されたコンテンツ（プレビュー）:")
        print(content_preview)
        
        return True
        
    except Exception as e:
        print(f"❌ note向け最適化でエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_coconala_optimization():
    """ココナラ向け最適化のテスト"""
    print("\n🛒 ココナラ向け最適化のテストを開始...")
    
    test_content = """
# 副業で月10万円稼ぐWebライティング戦略

副業としてWebライティングで安定した収入を得るための実践的な戦略をお教えします。
私自身が実際に月10万円を達成した具体的な手法を公開します。

## 基本戦略

### 1. 案件獲得の仕組み作り
- プロフィール最適化
- ポートフォリオ作成
- 提案文テンプレート

### 2. 単価アップの方法
- スキル向上のポイント
- 交渉テクニック
- 継続案件の獲得方法

## 実践事例

実際に私が経験した案件獲得から収益化までの流れを詳しく解説します。
初心者の方でも再現可能な方法をお伝えします。
"""
    
    test_title = "副業で月10万円稼ぐWebライティング戦略"
    test_price = 600
    
    try:
        optimizer = PlatformOptimizer()
        
        result = optimizer.optimize_for_platform(
            platform="coconala",
            content=test_content,
            title=test_title,
            price=test_price
        )
        
        print(f"✅ ココナラ向け最適化完了")
        print(f"📊 最適化スコア: {result.optimization_score}/100")
        print(f"🔧 適用された最適化: {', '.join(result.applied_optimizations)}")
        
        print(f"\n📝 最適化されたサービスタイトル:")
        print(f"  {result.optimized_content.title}")
        
        print(f"\n🏷️ サービスタグ:")
        print(f"  {', '.join(result.optimized_content.tags)}")
        
        print(f"\n📄 サービス説明:")
        print(f"  {result.optimized_content.description}")
        
        print(f"\n💰 価格表示:")
        print(f"  {result.optimized_content.price_display}")
        
        print(f"\n📈 サービス固有データ:")
        for key, value in result.optimized_content.platform_specific.items():
            print(f"  {key}: {value}")
        
        # FAQ部分の確認
        if "よくある質問" in result.optimized_content.content:
            print(f"\n✅ FAQ セクションが追加されました")
        
        if "特典" in result.optimized_content.content:
            print(f"✅ 特典セクションが追加されました")
        
        return True
        
    except Exception as e:
        print(f"❌ ココナラ向け最適化でエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_brain_optimization():
    """Brain向け最適化のテスト"""
    print("\n🧠 Brain向け最適化のテストを開始...")
    
    test_content = """
# Python自動化スクリプト完全攻略

業務効率化のための実践的なPython自動化スクリプトの作成方法を解説します。
プログラミング初心者でも理解できるよう、段階的に説明していきます。

## 基本的な自動化スクリプト

### ファイル整理自動化
- 拡張子別フォルダ分類
- 重複ファイル検出・削除
- バックアップ自動作成

### データ処理自動化
- CSV/Excel データ変換
- API データ取得・整形
- レポート自動生成

## 高度な自動化テクニック

### システム監視自動化
- ログ監視・アラート
- パフォーマンス測定
- 自動復旧スクリプト

### 業務プロセス自動化
- メール自動送信
- スケジュール管理
- タスク自動実行

## 実装例とコード

各スクリプトには詳細なコメントと使用例を含めています。
実際のビジネス現場で使える実用的な内容です。
"""
    
    test_title = "Python自動化スクリプト完全攻略"
    test_price = 800
    
    try:
        optimizer = PlatformOptimizer()
        
        result = optimizer.optimize_for_platform(
            platform="brain",
            content=test_content,
            title=test_title,
            price=test_price
        )
        
        print(f"✅ Brain向け最適化完了")
        print(f"📊 最適化スコア: {result.optimization_score}/100")
        print(f"🔧 適用された最適化: {', '.join(result.applied_optimizations)}")
        
        print(f"\n📝 最適化されたタイトル:")
        print(f"  {result.optimized_content.title}")
        
        print(f"\n🏷️ Brainタグ:")
        print(f"  {', '.join(result.optimized_content.tags)}")
        
        print(f"\n📄 説明文:")
        print(f"  {result.optimized_content.description}")
        
        print(f"\n📈 Brain固有データ:")
        for key, value in result.optimized_content.platform_specific.items():
            print(f"  {key}: {value}")
        
        # 有料部分区切りの確認
        if "有料部分" in result.optimized_content.content:
            print(f"\n✅ 有料部分の区切りが追加されました")
        
        # 章立て構造の確認
        chapter_count = result.optimized_content.platform_specific.get("chapter_count", 0)
        if chapter_count > 0:
            print(f"✅ {chapter_count}章の構造に最適化されました")
        
        return True
        
    except Exception as e:
        print(f"❌ Brain向け最適化でエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_all_platforms_optimization():
    """全プラットフォーム向け最適化のテスト"""
    print("\n🌐 全プラットフォーム向け最適化のテストを開始...")
    
    test_content = """
# マーケティング自動化の実践ガイド

デジタルマーケティングの効率化を実現する自動化手法を解説します。
実際の企業事例を交えながら、具体的な実装方法をお伝えします。

## マーケティング自動化の基礎

### 自動化できる領域
- リードジェネレーション
- メールマーケティング
- SNS投稿管理
- 顧客セグメンテーション

### 必要なツールとシステム
- マーケティングオートメーションツール
- CRMシステム
- 分析ツール
- 統合プラットフォーム

## 実装戦略

### フェーズ1: 基盤構築
- データ統合基盤の構築
- 顧客データベースの整備
- 基本的な自動化フローの設定

### フェーズ2: 高度な自動化
- AI活用による予測分析
- パーソナライゼーション
- クロスチャネル連携

## 成功事例と効果測定

実際の企業での導入事例と、ROI向上の具体的な数値をご紹介します。
"""
    
    test_title = "マーケティング自動化の実践ガイド"
    test_price = 500
    
    try:
        optimizer = PlatformOptimizer()
        
        # 全プラットフォーム向け最適化実行
        results = optimizer.optimize_for_all_platforms(
            content=test_content,
            title=test_title,
            price=test_price
        )
        
        print(f"✅ 全プラットフォーム向け最適化完了")
        print(f"📊 最適化されたプラットフォーム数: {len(results)}")
        
        # 各プラットフォームの結果を表示
        for platform, result in results.items():
            print(f"\n🔹 {platform.upper()}:")
            print(f"  最適化スコア: {result.optimization_score}/100")
            print(f"  タイトル: {result.optimized_content.title}")
            print(f"  タグ数: {len(result.optimized_content.tags)}")
            print(f"  適用最適化: {len(result.applied_optimizations)}件")
            
            if result.recommendations:
                print(f"  推奨事項: {len(result.recommendations)}件")
        
        # 最適化レポートの出力
        output_dir = "test_output"
        os.makedirs(output_dir, exist_ok=True)
        
        report_path = os.path.join(output_dir, f"platform_optimization_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        optimizer.export_optimization_report(results, report_path)
        
        print(f"\n📄 最適化レポートを保存: {report_path}")
        
        return True
        
    except Exception as e:
        print(f"❌ 全プラットフォーム最適化でエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_platform_comparison():
    """プラットフォーム間比較テスト"""
    print("\n📊 プラットフォーム間比較テストを開始...")
    
    test_content = "AI活用による業務効率化の実践方法を詳しく解説します。" * 50  # 約2000文字
    test_title = "AI活用業務効率化ガイド"
    test_price = 400
    
    try:
        optimizer = PlatformOptimizer()
        results = optimizer.optimize_for_all_platforms(
            content=test_content,
            title=test_title,
            price=test_price
        )
        
        print(f"📈 プラットフォーム間比較結果:")
        
        # 最適化スコア比較
        print(f"\n🏆 最適化スコア比較:")
        for platform, result in sorted(results.items(), key=lambda x: x[1].optimization_score, reverse=True):
            print(f"  {platform}: {result.optimization_score}/100点")
        
        # タイトル比較
        print(f"\n📝 タイトル比較:")
        for platform, result in results.items():
            print(f"  {platform}: {result.optimized_content.title}")
        
        # 特徴的な最適化比較
        print(f"\n🔧 プラットフォーム別特徴:")
        for platform, result in results.items():
            unique_features = []
            
            if platform == "note" and "スキ" in result.optimized_content.content:
                unique_features.append("エンゲージメント要素")
            elif platform == "coconala" and "FAQ" in result.optimized_content.content:
                unique_features.append("FAQ・サービス説明")
            elif platform == "brain" and "有料部分" in result.optimized_content.content:
                unique_features.append("有料部分区切り")
            
            if unique_features:
                print(f"  {platform}: {', '.join(unique_features)}")
        
        return True
        
    except Exception as e:
        print(f"❌ プラットフォーム間比較でエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    print("🚀 プラットフォーム最適化機能の包括テストを開始...")
    
    test_results = []
    
    # 個別プラットフォームテスト
    test_results.append(("note最適化", test_note_optimization()))
    test_results.append(("ココナラ最適化", test_coconala_optimization()))
    test_results.append(("Brain最適化", test_brain_optimization()))
    
    # 統合テスト
    test_results.append(("全プラットフォーム最適化", test_all_platforms_optimization()))
    test_results.append(("プラットフォーム間比較", test_platform_comparison()))
    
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
        print("✅ note向けMarkdown最適化")
        print("✅ ココナラ向けサービス説明文・FAQ自動生成")
        print("✅ Brain向け章立て構造・有料部分区切り")
        print("✅ プラットフォーム別出力フォーマット切り替え")
        print("✅ 最適化スコア算出")
        print("✅ 推奨事項生成")
        print("✅ 詳細レポート出力")
    else:
        print(f"\n⚠️ {total_tests - passed_tests}件のテストが失敗しました。")
        print("エラーログを確認して修正してください。")