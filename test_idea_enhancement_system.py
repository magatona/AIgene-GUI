#!/usr/bin/env python3
"""
アイデア昇華システムのテスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_idea_analysis():
    """アイデア分析機能のテスト"""
    print("🧪 アイデア分析機能のテストを開始...")
    
    try:
        from src.flows.premium_content_flow import PremiumContentFlow
        
        flow = PremiumContentFlow()
        
        # 様々なタイプのアイデアメモをテスト
        test_ideas = [
            # 成功体験型
            """
ブログで月50万稼いだ方法
3年で収益10倍になった
SNS 0→1万フォロワー
具体的な数字: PV50万、CVR3.2%
独自手法: 3ステップ戦略
""",
            # 失敗から学習型
            """
最初は全然だめだった
1年間収益0円
でも諦めなかった
失敗から学んだ3つのこと
今では月30万安定
""",
            # 手法・ツール型
            """
効率化ツール5選
毎日使ってる方法
時間短縮のコツ
自動化の仕組み
おすすめ設定
""",
            # 課題解決型
            """
読者の悩み: 継続できない
なぜ挫折するのか
継続のための工夫
モチベーション維持法
習慣化のテクニック
"""
        ]
        
        print("🔍 様々なアイデアタイプの分析テスト:")
        
        for i, idea in enumerate(test_ideas, 1):
            print(f"\n--- アイデア {i} ---")
            analysis = flow._analyze_user_ideas(idea.strip())
            
            # 分析結果の検証
            assert len(analysis) > 0, f"アイデア{i}の分析結果が空です"
            
            # 重要な要素が検出されているかチェック
            if "50万" in idea:
                assert "数値データ" in analysis, "数値データが検出されていません"
            
            if "だめだった" in idea:
                assert "失敗" in analysis, "失敗体験が検出されていません"
            
            if "ツール" in idea:
                assert "手法・ツール" in analysis, "手法・ツールが検出されていません"
            
            if "悩み" in idea:
                assert "課題・悩み" in analysis, "読者の課題が検出されていません"
            
            print(f"✅ アイデア{i}の分析成功")
            
            # 分析結果の一部を表示
            lines = analysis.split('\n')
            for line in lines[:3]:
                if line.strip():
                    print(f"   {line}")
        
        print("\n✅ アイデア分析機能テスト成功")
        return True
        
    except Exception as e:
        print(f"❌ アイデア分析テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_enhanced_prompt_generation():
    """強化されたプロンプト生成のテスト"""
    print("\n🧪 強化されたプロンプト生成テストを開始...")
    
    try:
        from src.flows.premium_content_flow import PremiumContentFlow
        
        flow = PremiumContentFlow()
        
        # テスト用の詳細情報
        detailed_info = {
            'writing_style': 'Z世代カジュアル',
            'content_memo': '''
ブログで月50万稼いだ方法
最初は全然だめだった
3年で収益10倍になった
SNS 0→1万フォロワー
具体的な数字: PV50万、CVR3.2%
独自手法: 3ステップ戦略
読者の悩み: 継続できない、収益化できない
失敗談も含める
'''
        }
        
        # ダミーの研究データ
        dummy_research_data = {
            'google_context': 'テスト用Google検索結果',
            'enhanced_google_results': [],
            'competitor_analysis': [],
            'trend_analysis': [],
            'content_gaps': [],
            'uniqueness_opportunities': ['独自の視点1', '独自の視点2'],
            'research_depth_score': 95
        }
        
        # プロンプト生成
        enhanced_prompt = flow._build_premium_prompt(
            "ブログで月50万円稼ぐ具体的な戦略", 
            dummy_research_data, 
            detailed_info
        )
        
        print("✅ 強化プロンプト生成成功")
        
        # プロンプト内容の検証
        required_elements = [
            "Z世代カジュアル",
            "記事内容メモ",
            "アイデア分析結果",
            "文体・テイスト指示",
            "アイデア昇華指示",
            "直感的で独創的なアイデア",
            "数値データ",
            "失敗・課題体験",
            "推奨記事構成"
        ]
        
        for element in required_elements:
            assert element in enhanced_prompt, f"必要な要素が含まれていません: {element}"
        
        print("✅ プロンプト内容検証成功")
        
        # プロンプトの重要部分を表示
        print("\n📋 生成されたプロンプト（重要部分）:")
        lines = enhanced_prompt.split('\n')
        
        # アイデア昇華指示部分を表示
        for i, line in enumerate(lines):
            if "【アイデア昇華指示】" in line:
                for j in range(i, min(i+8, len(lines))):
                    print(f"  {lines[j]}")
                break
        
        print("\n🎉 強化されたプロンプト生成テストが成功しました！")
        return True
        
    except Exception as e:
        print(f"❌ プロンプト生成テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False


def test_idea_enhancement_philosophy():
    """アイデア昇華哲学のテスト"""
    print("\n🧪 アイデア昇華哲学テストを開始...")
    
    try:
        # アイデア昇華の核心原則をテスト
        principles = [
            "直感的なアイデアの価値を最大化",
            "断片的な情報から本質を見抜く",
            "独創性と個性を活かす",
            "一見些細なアイデアも重要視",
            "失敗談を貴重な学びに変換",
            "読者の課題解決に直結",
            "オリジナリティを保持しながら品質向上"
        ]
        
        print("🎯 アイデア昇華の核心原則:")
        for i, principle in enumerate(principles, 1):
            print(f"{i:2d}. {principle}")
        
        # 実際のプロンプトに原則が反映されているかチェック
        from src.flows.premium_content_flow import PremiumContentFlow
        flow = PremiumContentFlow()
        
        test_prompt = flow._build_premium_prompt(
            "テストトピック", 
            {'research_depth_score': 90}, 
            {'writing_style': 'ビジネス標準', 'content_memo': 'テストメモ'}
        )
        
        # 重要な哲学的要素が含まれているかチェック
        philosophical_elements = [
            "直感的で独創的なアイデア",
            "本質的な価値を見抜く",
            "独創性と個性を最大限に活かす",
            "一見些細なアイデアも重要",
            "貴重な学びとして価値ある内容に変換",
            "オリジナリティを損なわずに"
        ]
        
        found_elements = 0
        for element in philosophical_elements:
            if element in test_prompt:
                found_elements += 1
        
        philosophy_score = (found_elements / len(philosophical_elements)) * 100
        print(f"\n📊 哲学反映度: {philosophy_score:.1f}% ({found_elements}/{len(philosophical_elements)})")
        
        assert philosophy_score >= 80, f"哲学反映度が不足: {philosophy_score}%"
        
        print("✅ アイデア昇華哲学テスト成功")
        return True
        
    except Exception as e:
        print(f"❌ 哲学テストエラー: {e}")
        return False


if __name__ == "__main__":
    print("🚀 アイデア昇華システムテストスイートを開始...")
    
    test_results = []
    
    # 各テストを実行
    test_results.append(("アイデア分析機能", test_idea_analysis()))
    test_results.append(("強化プロンプト生成", test_enhanced_prompt_generation()))
    test_results.append(("アイデア昇華哲学", test_idea_enhancement_philosophy()))
    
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
        print("\n🎉 アイデア昇華システムが完璧に実装されました！")
        print("\n✨ システムの特徴:")
        print("🧠 直感的アイデアの自動分析")
        print("💎 断片的情報から価値を抽出")
        print("🎯 個性と独創性を最大化")
        print("📈 失敗談も貴重な資産に変換")
        print("🔍 隠れた洞察を発見・活用")
        print("🎨 20種類の文体で表現")
        print("📋 最適な記事構成を自動提案")
        
        print("\n🚀 あなたの直感的で独創的なアイデアが、")
        print("   AIによって素晴らしい有料コンテンツに昇華されます！")
        
    else:
        print(f"\n⚠️ {total_tests - passed_tests}件のテストが失敗しました。")
        print("エラーログを確認して修正してください。")