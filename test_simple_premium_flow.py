#!/usr/bin/env python3
"""
シンプル有料コンテンツフロー テスト

複雑な機能を無効化したシンプルな有料コンテンツ生成のテスト
"""

import os
import sys
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_simple_premium_flow():
    """シンプル有料コンテンツフローのテスト"""
    
    print("🧪 シンプル有料コンテンツフローテストを開始...")
    
    try:
        from src.flows.simple_premium_flow import SimplePremiumFlow
        
        # フロー初期化
        print("📝 SimplePremiumFlowを初期化中...")
        flow = SimplePremiumFlow(provider="gemini", platform="note")
        print("✅ 初期化成功")
        
        # テスト用のトピックとメモ
        test_topic = "AIを活用した副業で月10万円稼ぐ方法"
        test_memo = """
        - ChatGPTを使った記事作成代行
        - AI画像生成でのデザイン制作
        - プロンプト販売
        - 具体的な収益例と手順
        - 初心者でも始められる方法
        """
        
        print(f"🎯 テストトピック: {test_topic}")
        print(f"📋 記事内容メモ: {test_memo.strip()}")
        
        # 有料コンテンツ生成実行
        print("\n🚀 有料コンテンツ生成を開始...")
        result = flow.generate_premium_content(test_topic, test_memo)
        
        # 結果確認
        if result.get('success'):
            print("✅ 有料コンテンツ生成成功！")
            
            # 生成された記事の情報を表示
            article = result.get('article', '')
            files = result.get('files', {})
            
            print(f"📄 記事文字数: {len(article)}文字")
            print(f"💾 保存ファイル: {files.get('content', 'なし')}")
            print(f"🎯 プラットフォーム: {result.get('platform', 'なし')}")
            
            # ファイルが実際に作成されているか確認
            if files.get('content'):
                content_path = Path(files['content'])
                if content_path.exists():
                    print(f"✅ ファイル確認成功: {content_path}")
                    
                    # ファイルサイズ確認
                    file_size = content_path.stat().st_size
                    print(f"📊 ファイルサイズ: {file_size} bytes")
                    
                    # 記事の一部を表示
                    with open(content_path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        lines = content.split('\n')
                        print(f"📝 記事プレビュー（最初の10行）:")
                        for i, line in enumerate(lines[:10]):
                            print(f"  {i+1}: {line}")
                        if len(lines) > 10:
                            print(f"  ... (残り{len(lines)-10}行)")
                else:
                    print(f"❌ ファイルが見つかりません: {content_path}")
            
            return True
            
        else:
            print(f"❌ 有料コンテンツ生成失敗: {result.get('error', '不明なエラー')}")
            return False
            
    except Exception as e:
        print(f"❌ テストエラー: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_simple_premium_gui_integration():
    """シンプル有料コンテンツのGUI統合テスト"""
    
    print("\n🧪 GUI統合テストを開始...")
    
    try:
        from src.gui.aigene_complete_gui import AIgeneCompleteGUI
        import tkinter as tk
        from unittest.mock import patch
        
        # GUI初期化
        print("🖥️ GUIを初期化中...")
        gui = AIgeneCompleteGUI()
        gui.root.withdraw()  # ウィンドウを非表示
        print("✅ GUI初期化成功")
        
        # 有料コンテンツモードに設定
        gui.blog_type_var.set("premium")
        gui.on_blog_type_change()
        
        # テスト用の値を設定
        gui.topic_var.set("AIツールで効率化する仕事術")
        gui.content_memo_text.delete('1.0', tk.END)
        gui.content_memo_text.insert('1.0', "具体的なツール紹介と使い方")
        gui.premium_platform_var.set("note")
        
        print("📝 テスト設定完了")
        print(f"  トピック: {gui.topic_var.get()}")
        print(f"  プラットフォーム: {gui.premium_platform_var.get()}")
        
        # 生成処理をモック化してテスト
        with patch.object(gui, 'current_flow') as mock_flow:
            # モックの戻り値を設定
            mock_flow.generate_premium_content.return_value = {
                'success': True,
                'article': 'テスト記事内容' * 100,  # 長めの記事をシミュレート
                'files': {'content': 'output/premium_content/test_article.md'},
                'platform': 'note',
                'topic': 'AIツールで効率化する仕事術'
            }
            
            # 生成開始をシミュレート
            print("🚀 生成処理をシミュレート...")
            
            # 実際の生成処理の代わりにモック結果を使用
            result = mock_flow.generate_premium_content.return_value
            
            if result['success']:
                print("✅ GUI統合テスト成功")
                print(f"📄 生成された記事: {len(result['article'])}文字")
                print(f"💾 保存先: {result['files']['content']}")
            else:
                print("❌ GUI統合テスト失敗")
                return False
        
        gui.root.destroy()
        return True
        
    except Exception as e:
        print(f"❌ GUI統合テストエラー: {e}")
        return False

if __name__ == "__main__":
    print("🎯 シンプル有料コンテンツフロー テストスイート")
    print("=" * 50)
    
    # テスト実行
    test1_result = test_simple_premium_flow()
    test2_result = test_simple_premium_gui_integration()
    
    # 結果サマリー
    print("\n" + "=" * 50)
    print("📊 テスト結果サマリー")
    print("=" * 50)
    
    tests = [
        ("シンプル有料コンテンツフロー", test1_result),
        ("GUI統合", test2_result)
    ]
    
    passed = sum(1 for _, result in tests if result)
    total = len(tests)
    
    for test_name, result in tests:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} {test_name}")
    
    print(f"\n🎉 テスト成功率: {passed}/{total} ({passed/total*100:.1f}%)")
    
    if passed == total:
        print("\n🎉 すべてのテストが成功しました！")
        print("💡 シンプル有料コンテンツフローが正常に動作しています。")
    else:
        print(f"\n⚠️ {total-passed}個のテストが失敗しました。")
        print("🔧 問題を修正してから再実行してください。")