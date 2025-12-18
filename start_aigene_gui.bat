@echo off
chcp 65001 >nul
title AIgene 完全版GUI

echo.
echo ========================================
echo 🚀 AIgene 完全版GUI 起動中...
echo ========================================
echo.

echo 🔧 依存関係チェック中...
python check_tkinter.py
if %errorLevel% neq 0 (
    echo ❌ Tkinter のチェックに失敗しました。
    echo 上記のデバッグ情報を確認してください。
    pause
    exit /b 1
)

echo 🎨 GUI起動中...
python src/gui/aigene_complete_gui.py

if %errorLevel% neq 0 (
    echo.
    echo ❌ GUI起動に失敗しました
    echo エラーログを確認してください
    pause
)

echo.
echo 👋 AIgene完全版GUIを終了しました
pause