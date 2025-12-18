import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import os
import threading
from pathlib import Path
import sys

class ArticleOptimizerWindow:
    def __init__(self, master, on_log_message=None):
        self.master = master
        self.on_log_message = on_log_message
        self.window = tk.Toplevel(master)
        self.window.title("📄 記事最適化投稿")
        self.window.geometry("900x700")
        
        self.create_widgets()

    def log(self, message):
        if self.on_log_message:
            self.on_log_message(message)
        else:
            print(message)

    def create_widgets(self):
        # メインフレーム
        main_frame = ttk.Frame(self.window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # タイトル
        title_label = ttk.Label(main_frame, text="📄 記事最適化投稿", font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 10))
        
        description_label = ttk.Label(
            main_frame,
            text="既存の記事ファイルを読み込み、最適化してWordPressに投稿します",
            font=('Arial', 10),
            foreground='#6c757d'
        )
        description_label.pack(pady=(0, 20))
        
        # ファイル選択エリア
        file_frame = ttk.LabelFrame(main_frame, text="📁 ファイル選択", padding="10")
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.selected_file_var = tk.StringVar(value="")
        
        file_btn_frame = ttk.Frame(file_frame)
        file_btn_frame.pack(fill=tk.X)
        
        select_file_btn = ttk.Button(file_btn_frame, text="📂 ファイルを選択...", command=self.select_file)
        select_file_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.file_path_label = ttk.Label(file_btn_frame, text="選択されたファイル: なし", foreground='#6c757d')
        self.file_path_label.pack(side=tk.LEFT)
        
        # 設定パネル
        settings_frame = ttk.LabelFrame(main_frame, text="⚙️ 設定", padding="10")
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 2列レイアウト
        left_settings = ttk.Frame(settings_frame)
        left_settings.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        right_settings = ttk.Frame(settings_frame)
        right_settings.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # ブログタイプ選択
        ttk.Label(left_settings, text="ブログタイプ:").grid(row=0, column=0, sticky="w", pady=5)
        self.blog_type_var = tk.StringVar(value="ai")
        blog_type_combo = ttk.Combobox(left_settings, textvariable=self.blog_type_var, state='readonly', width=20)
        blog_type_combo['values'] = ('ai', 'gaming', 'lifestyle', 'note', 'rakuten_room', 'premium')
        blog_type_combo.grid(row=0, column=1, sticky="ew", pady=5, padx=(5, 0))
        
        # 文末アフィリエイト有効化
        ttk.Label(left_settings, text="文末アフィリエイト:").grid(row=1, column=0, sticky="w", pady=5)
        self.enable_affiliate_var = tk.BooleanVar(value=True)
        affiliate_check = ttk.Checkbutton(left_settings, text="有効", variable=self.enable_affiliate_var)
        affiliate_check.grid(row=1, column=1, sticky="w", pady=5, padx=(5, 0))
        
        # 投稿ステータス選択
        ttk.Label(right_settings, text="投稿ステータス:").grid(row=0, column=0, sticky="w", pady=5)
        self.post_status_var = tk.StringVar(value="draft")
        status_combo = ttk.Combobox(right_settings, textvariable=self.post_status_var, state='readonly', width=20)
        status_combo['values'] = ('draft', 'publish')
        status_combo.grid(row=0, column=1, sticky="ew", pady=5, padx=(5, 0))
        
        left_settings.columnconfigure(1, weight=1)
        right_settings.columnconfigure(1, weight=1)
        
        # プレビューエリア
        preview_frame = ttk.LabelFrame(main_frame, text="👁️ プレビュー", padding="10")
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.preview_text = scrolledtext.ScrolledText(preview_frame, wrap=tk.WORD, font=('Arial', 10), height=15)
        self.preview_text.pack(fill=tk.BOTH, expand=True)
        self.preview_text.insert('1.0', "ファイルを選択すると、ここにプレビューが表示されます...")
        self.preview_text.config(foreground='#999')
        
        # 文字数カウント
        self.char_count_label = ttk.Label(preview_frame, text="文字数: 0文字", font=('Arial', 9), foreground='#6c757d')
        self.char_count_label.pack(anchor='e', pady=(5, 0))
        
        # 投稿ボタンと進行状況表示
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        # ステータスメッセージ
        self.status_message_var = tk.StringVar(value="準備完了")
        self.status_label = ttk.Label(button_frame, textvariable=self.status_message_var, font=('Arial', 10))
        self.status_label.pack(side=tk.LEFT, padx=(0, 10))
        
        # プログレスバー
        self.progress_bar = ttk.Progressbar(button_frame, mode='indeterminate', length=200)
        self.progress_bar.pack(side=tk.LEFT, padx=(0, 10))
        
        # 投稿ボタン
        self.publish_btn = ttk.Button(button_frame, text="🚀 WordPressに投稿", command=self.publish_article, 
                                style='Generate.TButton', state='disabled')
        self.publish_btn.pack(side=tk.RIGHT, padx=(0, 5))
        
        # 閉じるボタン
        self.close_btn = ttk.Button(button_frame, text="閉じる", command=self.window.destroy)
        self.close_btn.pack(side=tk.RIGHT)

    def select_file(self):
        try:
            file_path = filedialog.askopenfilename(
                title="記事ファイルを選択",
                filetypes=[
                    ("Markdown files", "*.md"),
                    ("Text files", "*.txt"),
                    ("All files", "*.*")
                ],
                initialdir="output"
            )
            
            if not file_path:
                return
            
            if not os.path.exists(file_path):
                messagebox.showerror("エラー", f"ファイルが見つかりません:\n{file_path}")
                return
            
            file_size = os.path.getsize(file_path)
            if file_size > 10 * 1024 * 1024:
                result = messagebox.askyesno(
                    "警告",
                    f"ファイルサイズが大きいです（{file_size / 1024 / 1024:.2f}MB）。\n"
                    "読み込みに時間がかかる可能性があります。\n\n"
                    "続行しますか？"
                )
                if not result:
                    return
            
            self.selected_file_var.set(file_path)
            self.file_path_label.config(text=f"選択: {Path(file_path).name}", foreground='#28a745')
            
            try:
                encodings = ['utf-8', 'shift-jis', 'euc-jp', 'cp932']
                content = None
                used_encoding = None
                
                for encoding in encodings:
                    try:
                        with open(file_path, 'r', encoding=encoding) as f:
                            content = f.read()
                        used_encoding = encoding
                        break
                    except UnicodeDecodeError:
                        continue
                    except PermissionError:
                        messagebox.showerror(
                            "エラー",
                            f"ファイルアクセス権限がありません:\n{file_path}\n\n"
                            "【対処法】\n"
                            "• ファイルが他のプログラムで開かれていないか確認してください\n"
                            "• ファイルの読み取り権限を確認してください"
                        )
                        return
                
                if content:
                    if not content.strip():
                        messagebox.showwarning("警告", "ファイルが空です")
                        return
                    
                    self.preview_text.delete('1.0', tk.END)
                    self.preview_text.insert('1.0', content)
                    self.preview_text.config(foreground='#000')
                    
                    char_count = len(content)
                    self.char_count_label.config(text=f"文字数: {char_count:,}文字 (エンコーディング: {used_encoding})")
                    
                    self.publish_btn.config(state='normal')
                    self.status_message_var.set("✅ ファイル読み込み完了")
                else:
                    error_msg = (
                        "ファイルを読み込めませんでした\n\n"
                        f"試したエンコーディング: {', '.join(encodings)}\n\n"
                        "【対処法】\n"
                        "• ファイルが正しいテキストファイルか確認してください\n"
                        "• ファイルのエンコーディングを確認してください"
                    )
                    messagebox.showerror("エラー", error_msg)
                    self.status_message_var.set("❌ ファイル読み込み失敗")
                    
            except FileNotFoundError:
                messagebox.showerror("エラー", f"ファイルが見つかりません:\n{file_path}")
                self.status_message_var.set("❌ ファイルが見つかりません")
                
            except PermissionError as e:
                messagebox.showerror(
                    "エラー",
                    f"ファイルアクセス権限がありません:\n{file_path}\n\n"
                    f"詳細: {str(e)}"
                )
                self.status_message_var.set("❌ アクセス権限エラー")
                
            except Exception as e:
                error_msg = (
                    f"ファイル読み込みエラー:\n{str(e)}\n\n"
                    "【対処法】\n"
                    "• ファイルが破損していないか確認してください\n"
                    "• 別のファイルを試してください"
                )
                messagebox.showerror("エラー", error_msg)
                self.status_message_var.set("❌ 読み込みエラー")
                
        except Exception as e:
            messagebox.showerror("エラー", f"予期しないエラー:\n{str(e)}")
            self.status_message_var.set("❌ エラー発生")

    def publish_article(self):
        file_path = self.selected_file_var.get()
        
        if not file_path:
            messagebox.showwarning("警告", "ファイルを選択してください")
            return
        
        self.publish_btn.config(state='disabled')
        self.close_btn.config(state='disabled')
        self.status_message_var.set("処理中...")
        self.progress_bar.start()
        
        def run_publish():
            try:
                from src.flows.article_optimizer_flow import ArticleOptimizerFlow
                
                flow = ArticleOptimizerFlow(blog_type=self.blog_type_var.get())
                result = flow.optimize_and_publish(
                    file_path=file_path,
                    enable_end_affiliate=self.enable_affiliate_var.get(),
                    post_status=self.post_status_var.get()
                )
                
                def update_ui():
                    self.progress_bar.stop()
                    self.publish_btn.config(state='normal')
                    self.close_btn.config(state='normal')
                    
                    if result.get('success'):
                        self.status_message_var.set("✅ 投稿成功！")
                        
                        duration = result.get('duration', 0)
                        duration_str = f"\n処理時間: {duration:.1f}秒" if duration > 0 else ""
                        
                        if 'post_url' in result:
                            success_msg = f"✅ WordPress投稿成功！\n\n"
                            success_msg += f"タイトル: {result.get('title', 'N/A')}\n"
                            success_msg += f"投稿ID: {result.get('post_id', 'N/A')}\n"
                            success_msg += f"URL: {result.get('post_url', 'N/A')}\n"
                            success_msg += f"ステータス: {result.get('status', 'N/A')}"
                            success_msg += duration_str
                        else:
                            success_msg = f"✅ ファイル保存成功！\n\n"
                            success_msg += f"タイトル: {result.get('title', 'N/A')}\n"
                            success_msg += f"保存先: {result.get('saved_path', 'N/A')}"
                            success_msg += duration_str
                        
                        messagebox.showinfo("成功", success_msg)
                        
                        self.window.after(0, lambda: self.log(f"📄 記事最適化投稿: {result.get('title', 'N/A')}"))
                        
                    else:
                        self.status_message_var.set("❌ 投稿失敗")
                        
                        error_msg = result.get('error', '不明なエラー')
                        error_step = result.get('step', 'unknown')
                        
                        step_messages = {
                            'file_reading': '📖 ファイル読み込み',
                            'affiliate_generation': '🔗 アフィリエイト生成',
                            'metadata_generation': '📝 メタデータ生成',
                            'wordpress_publishing': '🚀 WordPress投稿',
                            'file_saving': '💾 ファイル保存',
                            'interrupted': '⚠️ 処理中断',
                            'unknown': '❓ 不明な段階'
                        }
                        
                        step_name = step_messages.get(error_step, error_step)
                        
                        detailed_error = f"投稿に失敗しました\n\n"
                        detailed_error += f"エラー段階: {step_name}\n"
                        detailed_error += f"エラー内容: {error_msg}\n\n"
                        
                        if error_step == 'file_reading':
                            detailed_error += "【対処法】\n"
                            detailed_error += "• ファイルが存在するか確認してください\n"
                            detailed_error += "• ファイルが他のプログラムで開かれていないか確認してください\n"
                            detailed_error += "• ファイルのエンコーディングを確認してください"
                        elif error_step == 'wordpress_publishing':
                            detailed_error += "【対処法】\n"
                            detailed_error += "• WordPress設定（URL、ユーザー名、パスワード）を確認してください\n"
                            detailed_error += "• ネットワーク接続を確認してください\n"
                            detailed_error += "• WordPressサイトが正常に動作しているか確認してください"
                        elif error_step == 'file_saving':
                            detailed_error += "【対処法】\n"
                            detailed_error += "• 保存先ディレクトリの書き込み権限を確認してください\n"
                            detailed_error += "• ディスク容量を確認してください"
                        
                        messagebox.showerror("エラー", detailed_error)
                        
                        self.window.after(0, lambda: self.log(f"❌ 記事最適化投稿エラー: {error_msg}"))
                
                self.window.after(0, update_ui)
                
            except ImportError as e:
                def show_error():
                    self.progress_bar.stop()
                    self.publish_btn.config(state='normal')
                    self.close_btn.config(state='normal')
                    self.status_message_var.set("❌ モジュールエラー")
                    
                    error_msg = f"必要なモジュールが見つかりません:\n{str(e)}\n\n"
                    error_msg += "【対処法】\n"
                    error_msg += "• requirements.txtから必要なパッケージをインストールしてください\n"
                    error_msg += "• pip install -r requirements.txt"
                    
                    messagebox.showerror("モジュールエラー", error_msg)
                    self.window.after(0, lambda: self.log(f"❌ モジュールエラー: {str(e)}"))
                
                self.window.after(0, show_error)
                
            except Exception as e:
                def show_error():
                    self.progress_bar.stop()
                    self.publish_btn.config(state='normal')
                    self.close_btn.config(state='normal')
                    self.status_message_var.set("❌ エラー発生")
                    
                    error_msg = f"処理中にエラーが発生しました:\n{str(e)}\n\n"
                    error_msg += "【対処法】\n"
                    error_msg += "• ログファイル（logs/article_optimizer_errors_*.log）を確認してください\n"
                    error_msg += "• 問題が解決しない場合は、開発者に連絡してください"
                    
                    messagebox.showerror("エラー", error_msg)
                    self.window.after(0, lambda: self.log(f"❌ 予期しないエラー: {str(e)}"))
                
                self.window.after(0, show_error)
        
        thread = threading.Thread(target=run_publish, daemon=True)
        thread.start()
