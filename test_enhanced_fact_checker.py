#!/usr/bin/env python3
"""
強化ファクトチェッカーのテスト
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.validators.enhanced_fact_checker import EnhancedFactChecker, FactCheckResult
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def test_enhanced_fact_checker_basic():
    """基本的な強化ファクトチェック機能のテスト"""
    print("=== 強化ファクトチェッカー基本テスト ===")
    
    try:
        checker = EnhancedFactChecker()
        
        test_title = "2025年最新のAI技術動向"
        test_content = """
# 2025年最新のAI技術動向

## はじめに
2025年、AI技術は急速に進化しています。

## 主要な動向
- GPT-5は2024年12月にリリースされました
- Claude 4.5は最大200Kトークンのコンテキストウィンドウを持ちます
- Gemini 2.5は画像生成機能を搭載しています
- ChatGPTの月額料金は現在20ドルです

## 技術的進歩
- 新しいTransformerアーキテクチャにより処理速度が50%向上
- マルチモーダル機能により画像と音声の同時処理が可能
- 量子コンピューティングとの統合により計算能力が飛躍的に向上

## まとめ
AI技術の進化は止まりません。
"""
        
        print("📝 ファクトチェック実行中...")
        result = checker.verify_premium_content(test_title, test_content)
        
        print("\n✅ ファクトチェック完了")
        print(f"📊 結果サマリー:")
        print(f"  - 総主張数: {result.total_claims}")
        print(f"  - 正確な主張: {result.verified_claims}")
        print(f"  - 不正確な主張: {result.inaccurate_claims}")
        print(f"  - 不明な主張: {result.uncertain_claims}")
        print(f"  - 精度スコア: {result.overall_accuracy_score:.2f}")
        print(f"  - 信頼性スコア: {result.credibility_score:.2f}")
        
        if result.improvement_suggestions:
            print(f"\n💡 改善提案:")
            for suggestion in result.improvement_suggestions[:3]:
                print(f"  - {suggestion}")
        
        # 主張の詳細表示
        if result.claims:
            print(f"\n📋 主張詳細 (最初の3個):")
            for i, claim in enumerate(result.claims[:3], 1):
                status_emoji = {
                    'accurate': '✅',
                    'inaccurate': '❌',
                    'uncertain': '❓',
                    'needs_update': '🔄'
                }.get(claim.verification_result, '❓')
                
                print(f"  {i}. {status_emoji} {claim.text[:80]}...")
                print(f"     カテゴリ: {claim.category}, 重要度: {claim.importance}")
                print(f"     信頼度: {claim.confidence_level:.2f}, 情報源: {len(claim.sources_found)}個")
        
        return True
        
    except Exception as e:
        print(f"❌ テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_fact_check_report_generation():
    """ファクトチェックレポート生成のテスト"""
    print("\n=== レポート生成テスト ===")
    
    try:
        checker = EnhancedFactChecker()
        
        test_content = """
# テスト記事

## 技術情報
- iPhone 15は2023年9月に発売されました
- ChatGPT-4の月額料金は20ドルです
- Pythonは1991年に初回リリースされました

## まとめ
これらは検証可能な事実です。
"""
        
        result = checker.verify_premium_content("テスト記事", test_content)
        
        # レポート保存テスト
        report_path = checker.save_fact_check_report(result, "test_output")
        
        if report_path and os.path.exists(report_path):
            print(f"✅ レポート保存成功: {report_path}")
            
            # JSONファイルの内容確認
            import json
            with open(report_path, 'r', encoding='utf-8') as f:
                report_data = json.load(f)
            
            print(f"📄 レポート内容:")
            print(f"  - コンテンツID: {report_data['content_id']}")
            print(f"  - 検証日時: {report_data['timestamp']}")
            print(f"  - 総合スコア: {report_data['overall_accuracy_score']}")
            
            return True
        else:
            print("❌ レポート保存失敗")
            return False
            
    except Exception as e:
        print(f"❌ レポート生成テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_correction_application():
    """修正適用機能のテスト"""
    print("\n=== 修正適用テスト ===")
    
    try:
        checker = EnhancedFactChecker()
        
        # 意図的に不正確な情報を含むテスト内容
        test_content = """
# テスト記事

## 情報
- iPhone 15は2022年に発売されました（実際は2023年）
- ChatGPTの月額料金は10ドルです（実際は20ドル）

## まとめ
これらの情報を確認してください。
"""
        
        # ファクトチェック実行
        result = checker.verify_premium_content("修正テスト", test_content)
        
        # 修正適用
        corrected_content, corrections_count = checker.apply_corrections(test_content, result)
        
        print(f"📝 修正結果:")
        print(f"  - 修正箇所数: {corrections_count}")
        
        if corrections_count > 0:
            print(f"  - 修正前の長さ: {len(test_content)}")
            print(f"  - 修正後の長さ: {len(corrected_content)}")
            print("✅ 修正適用成功")
        else:
            print("ℹ️ 修正対象なし（または修正適用されず）")
        
        return True
        
    except Exception as e:
        print(f"❌ 修正適用テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """メインテスト実行"""
    print("🚀 強化ファクトチェッカー統合テスト開始\n")
    
    tests = [
        ("基本機能テスト", test_enhanced_fact_checker_basic),
        ("レポート生成テスト", test_fact_check_report_generation),
        ("修正適用テスト", test_correction_application)
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n{'='*50}")
        result = test_func()
        results.append((test_name, result))
    
    # 結果サマリー
    print(f"\n{'='*50}")
    print("📊 テスト結果サマリー")
    print(f"{'='*50}")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
        if result:
            passed += 1
    
    print(f"\n🎯 総合結果: {passed}/{len(tests)} テスト通過")
    
    if passed == len(tests):
        print("🎉 全テスト通過！強化ファクトチェッカーの実装が完了しました。")
    else:
        print("⚠️ 一部テストが失敗しました。実装を確認してください。")


if __name__ == "__main__":
    main()