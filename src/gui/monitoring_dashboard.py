#!/usr/bin/env python3
"""
AIgene 自動記事生成監視ダッシュボード

リアルタイムで自動記事生成の状況を監視するGUIアプリケーション
"""

import os
import sys
import json
import logging
import threading
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional

# GUI関連のインポート
try:
    import tkinter as tk
    from tkinter import ttk, scrolledtext, messagebox
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    import matplotlib.dates as mdates
except ImportError as e:
    print(f"GUI依存関係が不足しています: {e}")
    print("以下のコマンドでインストールしてください:")
    print("pip install matplotlib")
    sys.exit(1)

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

class AIgeneMonitoringDashboard:
    """AIgene監視ダッシュボード"""
    
    def __init__(self):
        """初期化"""
        self.root = tk.Tk()
        self.root.title("AIgene 自動記事生成監視ダッシュボード")
        self.root.geometry("1200x800")
        
        # データ保存用
        self.execution_history = []
        self.current_status = "待機中"
        self.last_execution = None
        self.next_execution = None
        
        # 監視スレッド制御
        self.monitoring_active = True
        
        # GUI要素を初期化
        self.setup_gui()
        
        # 監視スレッドを開始
        self.monitoring_thread = threading.Thread(target=self.monitor_loop, daemon=True)
        self.monitoring_thread.start()
        
        # 初期データを読み込み
        self.load_execution_history()
        self.update_display()
    
    def setup_gui(self):
        """GUI要素をセットアップ"""
        # メインフレーム
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # ウィンドウのリサイズ設定
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # タイトル
        title_label = ttk.Label(main_frame, text="AIgene 自動記事生成監視ダッシュボード", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # ステータス表示エリア
        self.setup_status_area(main_frame)
        
        # 制御ボタンエリア
        self.setup_control_area(main_frame)
        
        # ログ表示エリア
        self.setup_log_area(main_frame)
        
        # 統計グラフエリア
        self.setup_chart_area(main_frame)
    
    def setup_status_area(self, parent):
        """ステータス表示エリアをセットアップ"""
        status_frame = ttk.LabelFrame(parent, text="現在のステータス", padding="10")
        status_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # ステータス情報
        self.status_var = tk.StringVar(value="待機中")
        self.last_exec_var = tk.StringVar(value="未実行")
        self.next_exec_var = tk.StringVar(value="計算中...")
        self.total_articles_var = tk.StringVar(value="0")
        
        ttk.Label(status_frame, text="実行状態:").grid(row=0, column=0, sticky=tk.W)
        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, 
                                     font=("Arial", 10, "bold"))
        self.status_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        ttk.Label(status_frame, text="最終実行:").grid(row=1, column=0, sticky=tk.W)
        ttk.Label(status_frame, textvariable=self.last_exec_var).grid(row=1, column=1, sticky=tk.W, padx=(10, 0))
        
        ttk.Label(status_frame, text="次回実行:").grid(row=2, column=0, sticky=tk.W)
        ttk.Label(status_frame, textvariable=self.next_exec_var).grid(row=2, column=1, sticky=tk.W, padx=(10, 0))
        
        ttk.Label(status_frame, text="総記事数:").grid(row=3, column=0, sticky=tk.W)
        ttk.Label(status_frame, textvariable=self.total_articles_var).grid(row=3, column=1, sticky=tk.W, padx=(10, 0))
    
    def setup_control_area(self, parent):
        """制御ボタンエリアをセットアップ"""
        control_frame = ttk.LabelFrame(parent, text="制御", padding="10")
        control_frame.grid(row=1, column=2, sticky=(tk.W, tk.E, tk.N), pady=(0, 10), padx=(10, 0))
        
        # ボタン
        ttk.Button(control_frame, text="手動実行", 
                  command=self.manual_execution).grid(row=0, column=0, pady=2, sticky=tk.W+tk.E)
        
        ttk.Button(control_frame, text="ログ更新", 
                  command=self.refresh_logs).grid(row=1, column=0, pady=2, sticky=tk.W+tk.E)
        
        ttk.Button(control_frame, text="設定", 
                  command=self.open_settings).grid(row=2, column=0, pady=2, sticky=tk.W+tk.E)
        
        ttk.Button(control_frame, text="ログフォルダを開く", 
                  command=self.open_log_folder).grid(row=3, column=0, pady=2, sticky=tk.W+tk.E)
        
        # 自動更新チェックボックス
        self.auto_refresh_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(control_frame, text="自動更新", 
                       variable=self.auto_refresh_var).grid(row=4, column=0, pady=5, sticky=tk.W)
        
        # スケジューラー制御
        ttk.Separator(control_frame, orient='horizontal').grid(row=5, column=0, sticky=(tk.W, tk.E), pady=10)
        
        # スケジューラー状態表示
        self.scheduler_status_var = tk.StringVar(value="確認中...")
        ttk.Label(control_frame, text="自動実行:").grid(row=6, column=0, sticky=tk.W)
        self.scheduler_status_label = ttk.Label(control_frame, textvariable=self.scheduler_status_var, 
                                               font=("Arial", 9, "bold"))
        self.scheduler_status_label.grid(row=7, column=0, sticky=tk.W)
        
        # スケジューラー制御ボタン
        self.scheduler_button = ttk.Button(control_frame, text="スケジューラー制御", 
                                          command=self.toggle_scheduler)
        self.scheduler_button.grid(row=8, column=0, pady=5, sticky=tk.W+tk.E)
    
    def setup_log_area(self, parent):
        """ログ表示エリアをセットアップ"""
        log_frame = ttk.LabelFrame(parent, text="実行ログ", padding="10")
        log_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        # ログテキストエリア
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=80)
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
    
    def setup_chart_area(self, parent):
        """統計グラフエリアをセットアップ"""
        chart_frame = ttk.LabelFrame(parent, text="実行統計", padding="10")
        chart_frame.grid(row=2, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10), padx=(10, 0))
        
        # Matplotlibグラフ
        self.fig = Figure(figsize=(4, 6), dpi=80)
        self.canvas = FigureCanvasTkAgg(self.fig, chart_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.update_chart()
    
    def monitor_loop(self):
        """監視ループ（別スレッドで実行）"""
        while self.monitoring_active:
            try:
                if self.auto_refresh_var.get():
                    self.root.after(0, self.update_display)
                time.sleep(30)  # 30秒ごとに更新
            except Exception as e:
                logging.error(f"監視ループエラー: {e}")
                time.sleep(60)
    
    def load_execution_history(self):
        """実行履歴を読み込み"""
        try:
            status_file = Path("logs/execution_status.log")
            if status_file.exists():
                with open(status_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                self.execution_history = []
                for line in lines[-50:]:  # 最新50件
                    if line.strip():
                        try:
                            parts = line.strip().split(' - ')
                            if len(parts) >= 2:
                                timestamp_str = parts[0]
                                status = parts[1]
                                
                                # 日時をパース
                                timestamp = datetime.strptime(timestamp_str, "%Y/%m/%d %H:%M:%S")
                                
                                self.execution_history.append({
                                    'timestamp': timestamp,
                                    'status': status,
                                    'success': '終了コード: 0' in status
                                })
                        except Exception as e:
                            continue
                
                if self.execution_history:
                    self.last_execution = self.execution_history[-1]['timestamp']
        
        except Exception as e:
            logging.error(f"実行履歴読み込みエラー: {e}")
    
    def update_display(self):
        """表示を更新"""
        try:
            # 実行履歴を再読み込み
            self.load_execution_history()
            
            # ステータス更新
            if self.execution_history:
                last_exec = self.execution_history[-1]
                self.last_exec_var.set(last_exec['timestamp'].strftime("%Y/%m/%d %H:%M:%S"))
                
                if last_exec['success']:
                    self.status_var.set("✅ 正常")
                    self.status_label.config(foreground="green")
                else:
                    self.status_var.set("❌ エラー")
                    self.status_label.config(foreground="red")
            
            # 次回実行時刻を計算
            if self.last_execution:
                next_exec = self.last_execution + timedelta(hours=1)
                self.next_exec_var.set(next_exec.strftime("%Y/%m/%d %H:%M:%S"))
            
            # 総記事数を更新
            success_count = sum(1 for h in self.execution_history if h['success'])
            self.total_articles_var.set(str(success_count))
            
            # スケジューラー状態を更新
            self.update_scheduler_status()
            
            # ログを更新
            self.update_logs()
            
            # グラフを更新
            self.update_chart()
            
        except Exception as e:
            logging.error(f"表示更新エラー: {e}")
    
    def update_logs(self):
        """ログ表示を更新"""
        try:
            # 最新のログファイルを取得
            log_dir = Path("logs")
            if log_dir.exists():
                log_files = list(log_dir.glob("auto_generation_*.log"))
                if log_files:
                    latest_log = max(log_files, key=lambda f: f.stat().st_mtime)
                    
                    with open(latest_log, 'r', encoding='utf-8') as f:
                        content = f.read()
                    
                    # ログテキストを更新
                    self.log_text.delete(1.0, tk.END)
                    self.log_text.insert(tk.END, content)
                    self.log_text.see(tk.END)
        
        except Exception as e:
            logging.error(f"ログ更新エラー: {e}")
    
    def update_chart(self):
        """統計グラフを更新"""
        try:
            self.fig.clear()
            
            if not self.execution_history:
                return
            
            # 成功/失敗の統計
            ax1 = self.fig.add_subplot(211)
            success_count = sum(1 for h in self.execution_history if h['success'])
            failure_count = len(self.execution_history) - success_count
            
            labels = ['成功', '失敗']
            sizes = [success_count, failure_count]
            colors = ['#90EE90', '#FFB6C1']
            
            if sum(sizes) > 0:
                ax1.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
                ax1.set_title('実行結果')
            
            # 時系列グラフ
            ax2 = self.fig.add_subplot(212)
            if len(self.execution_history) > 1:
                timestamps = [h['timestamp'] for h in self.execution_history[-24:]]  # 最新24時間
                success_flags = [1 if h['success'] else 0 for h in self.execution_history[-24:]]
                
                ax2.plot(timestamps, success_flags, 'o-', color='blue', markersize=4)
                ax2.set_ylim(-0.1, 1.1)
                ax2.set_ylabel('成功(1)/失敗(0)')
                ax2.set_title('最近24時間の実行状況')
                ax2.xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
                ax2.tick_params(axis='x', rotation=45)
            
            self.fig.tight_layout()
            self.canvas.draw()
            
        except Exception as e:
            logging.error(f"グラフ更新エラー: {e}")
    
    def manual_execution(self):
        """手動実行"""
        try:
            result = messagebox.askyesno("手動実行", "記事生成を手動で実行しますか？")
            if result:
                self.status_var.set("🔄 実行中...")
                self.status_label.config(foreground="orange")
                
                # 別スレッドで実行
                threading.Thread(target=self._run_manual_execution, daemon=True).start()
        
        except Exception as e:
            messagebox.showerror("エラー", f"手動実行エラー: {e}")
    
    def _run_manual_execution(self):
        """手動実行の実際の処理"""
        try:
            import subprocess
            
            # バッチファイルを実行
            batch_file = Path("run_auto_article_generation.bat")
            if batch_file.exists():
                result = subprocess.run([str(batch_file), "manual"], 
                                      capture_output=True, text=True, cwd=".")
                
                # 結果を表示更新
                self.root.after(0, self.update_display)
                
                if result.returncode == 0:
                    self.root.after(0, lambda: messagebox.showinfo("完了", "記事生成が完了しました"))
                else:
                    self.root.after(0, lambda: messagebox.showerror("エラー", f"実行エラー: {result.stderr}"))
            else:
                self.root.after(0, lambda: messagebox.showerror("エラー", "バッチファイルが見つかりません"))
        
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("エラー", f"実行エラー: {e}"))
    
    def refresh_logs(self):
        """ログを手動更新"""
        self.update_display()
        messagebox.showinfo("更新完了", "ログを更新しました")
    
    def open_settings(self):
        """設定ダイアログを開く"""
        messagebox.showinfo("設定", "設定機能は今後実装予定です")
    
    def open_log_folder(self):
        """ログフォルダを開く"""
        try:
            import subprocess
            log_dir = Path("logs")
            if log_dir.exists():
                subprocess.run(f'explorer "{log_dir.absolute()}"', shell=True)
            else:
                messagebox.showwarning("警告", "ログフォルダが見つかりません")
        except Exception as e:
            messagebox.showerror("エラー", f"フォルダを開けませんでした: {e}")
    
    def update_scheduler_status(self):
        """スケジューラー状態を更新"""
        try:
            import subprocess
            
            # スケジューラーの状態をチェック
            result = subprocess.run(['schtasks', '/query', '/tn', 'AIgene_AutoGeneration'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                self.scheduler_status_var.set("✅ 有効")
                self.scheduler_status_label.config(foreground="green")
                self.scheduler_button.config(text="スケジューラーを停止")
            else:
                self.scheduler_status_var.set("❌ 無効")
                self.scheduler_status_label.config(foreground="red")
                self.scheduler_button.config(text="スケジューラーを開始")
                
        except Exception as e:
            self.scheduler_status_var.set("❓ 不明")
            self.scheduler_status_label.config(foreground="orange")
            logger.error(f"スケジューラー状態確認エラー: {e}")
    
    def toggle_scheduler(self):
        """スケジューラーのオン/オフを切り替え"""
        try:
            import subprocess
            
            # 現在の状態をチェック
            result = subprocess.run(['schtasks', '/query', '/tn', 'AIgene_AutoGeneration'], 
                                  capture_output=True, text=True)
            
            if result.returncode == 0:
                # スケジューラーが有効な場合は停止
                confirm = messagebox.askyesno("確認", 
                    "自動実行スケジューラーを停止しますか？\n\n"
                    "停止後は手動実行のみになります。")
                
                if confirm:
                    stop_result = subprocess.run(['schtasks', '/delete', '/tn', 'AIgene_AutoGeneration', '/f'], 
                                               capture_output=True, text=True)
                    
                    if stop_result.returncode == 0:
                        messagebox.showinfo("完了", "自動実行スケジューラーを停止しました。")
                        self.update_scheduler_status()
                    else:
                        messagebox.showerror("エラー", f"スケジューラーの停止に失敗しました。\n{stop_result.stderr}")
            else:
                # スケジューラーが無効な場合は開始
                confirm = messagebox.askyesno("確認", 
                    "自動実行スケジューラーを開始しますか？\n\n"
                    "毎時間自動で記事生成を実行します。")
                
                if confirm:
                    # バッチファイルのパスを取得
                    batch_file = Path("run_auto_article_generation.bat").absolute()
                    
                    start_result = subprocess.run([
                        'schtasks', '/create', '/tn', 'AIgene_AutoGeneration', 
                        '/tr', f'"{batch_file}" auto', 
                        '/sc', 'hourly', '/mo', '1', '/st', '09:00', 
                        '/ru', 'SYSTEM', '/f'
                    ], capture_output=True, text=True)
                    
                    if start_result.returncode == 0:
                        messagebox.showinfo("完了", 
                            "自動実行スケジューラーを開始しました。\n\n"
                            "毎時間（9:00開始）自動で記事生成を実行します。")
                        self.update_scheduler_status()
                    else:
                        messagebox.showerror("エラー", 
                            f"スケジューラーの開始に失敗しました。\n"
                            f"管理者権限で実行してください。\n\n"
                            f"エラー: {start_result.stderr}")
                        
        except Exception as e:
            messagebox.showerror("エラー", f"スケジューラー制御エラー: {e}")
    
    def run(self):
        """GUIアプリケーションを実行"""
        try:
            self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
            self.root.mainloop()
        except Exception as e:
            logging.error(f"GUI実行エラー: {e}")
    
    def on_closing(self):
        """アプリケーション終了時の処理"""
        self.monitoring_active = False
        self.root.destroy()


def main():
    """メイン関数"""
    try:
        # ログ設定
        logging.basicConfig(level=logging.INFO, 
                          format='%(asctime)s - %(levelname)s - %(message)s')
        
        # ダッシュボードを起動
        dashboard = AIgeneMonitoringDashboard()
        dashboard.run()
        
    except Exception as e:
        print(f"ダッシュボード起動エラー: {e}")
        input("Enterキーを押して終了...")


if __name__ == "__main__":
    main()