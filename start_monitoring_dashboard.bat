@echo off
REM AIgene 監視ダッシュボード起動

echo ========================================
echo AIgene 監視ダッシュボード起動中...
echo ========================================

REM プロジェクトディレクトリに移動
cd /d "%~dp0"

REM Python仮想環境をアクティベート（存在する場合）
if exist "venv\Scripts\activate.bat" (
    echo 仮想環境をアクティベート中...
    call venv\Scripts\activate.bat
)

REM 必要な依存関係をチェック・インストール
echo 依存関係をチェック中...
python -c "import matplotlib" 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo matplotlibをインストール中...
    pip install matplotlib
)

REM ダッシュボードを起動
echo ダッシュボードを起動中...
python src\gui\monitoring_dashboard.py

pause