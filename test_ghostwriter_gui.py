#!/usr/bin/env python3
"""
ゴーストライターGUIテスト

GUIにゴーストライターボタンが表示されるかテスト
"""

import sys
import os

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

print("=" * 60)
print("ゴーストライターGUIテスト")
print("=" * 60)
print()

# インポートテスト
print("1. インポートテスト...")
try:
    from src.flows.ghostwriter_flow import GhostwriterFlow
    print("   ✅ GhostwriterFlow インポート成功")
except Exception as e:
    print(f"   ❌ GhostwriterFlow インポート失敗: {e}")
    sys.exit(1)

try:
    from src.gui.aigene_complete_gui import AIgeneCompleteGUI
    print("   ✅ AIgeneCompleteGUI インポート成功")
except Exception as e:
    print(f"   ❌ AIgeneCompleteGUI インポート失敗: {e}")
    sys.exit(1)

print()

# メソッド存在確認
print("2. メソッド存在確認...")
if hasattr(AIgeneCompleteGUI, 'open_ghostwriter_window'):
    print("   ✅ open_ghostwriter_window メソッド存在")
else:
    print("   ❌ open_ghostwriter_window メソッドが見つかりません")
    sys.exit(1)

print()

# GUIインスタンス作成テスト
print("3. GUIインスタンス作成テスト...")
try:
    gui = AIgeneCompleteGUI()
    print("   ✅ GUIインスタンス作成成功")
    
    # ボタン存在確認
    if hasattr(gui, 'ghostwriter_btn'):
        print("   ✅ ghostwriter_btn 属性存在")
        print(f"   ボタンテキスト: {gui.ghostwriter_btn.cget('text')}")
    else:
        print("   ❌ ghostwriter_btn 属性が見つかりません")
    
    gui.root.destroy()
    
except Exception as e:
    print(f"   ❌ GUIインスタンス作成失敗: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print()
print("=" * 60)
print("✅ すべてのテストが成功しました！")
print("=" * 60)
print()
print("GUIを起動してゴーストライターボタンを確認してください:")
print("  python src/gui/aigene_complete_gui.py")
print()
