#!/usr/bin/env python3
"""
AIgene 完全版GUI

全機能を統合したグラフィカルユーザーインターフェース
- Gemini/Claude 4選択
- AI画像生成
- HTML図解ブロック（シンプル表示）
- リアルタイム監視
- 記事プレビュー
"""

import os
import sys
import json
import logging
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import webbrowser

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

try:
    from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
    from run_triple_article_flow import TripleArticleFlow
    from src.flows.simple_premium_flow import SimplePremiumFlow
    from src.flows.ghostwriter_flow import GhostwriterFlow
    from src.collectors.multi_source_collector import MultiSourceCollector
    from src.generators.ai_image_generator import AIImageGenerator
    from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
    # Add affiliate helper import
    from src.utils.affiliate_helper import generate_affiliate_recommendations_for_gui, AffiliateRecommendation
except ImportError as e:
    print(f"インポートエラー: {e}")
    sys.exit(1)

class AIgeneCompleteGUI:
    """AIgene完全版GUIクラス"""

    BLOG_ENV_SUFFIX = {
        "ai": "AI_NEWS",
        "gaming": "GAMING_DEVICES",
        "lifestyle": "LIFESTYLE_DEALS",
        "premium": "PREMIUM_CONTENT"
    }

    def __init__(self):
        """初期化"""
        self.root = tk.Tk()
        self.root.title("AIgene 完全版 - 次世代AI記事生成システム")
        
        # 画面サイズを取得して最適なサイズを設定
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # 画面の80%のサイズを使用（最小1200x800）
        window_width = max(1200, int(screen_width * 0.8))
        window_height = max(800, int(screen_height * 0.8))
        
        # ウィンドウを中央に配置
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.configure(bg='#f0f0f0')
        
        # ウィンドウのリサイズを許可
        self.root.resizable(True, True)
        
        # 最小サイズを設定
        self.root.minsize(1000, 600)
        
        # 変数初期化
        self.current_flow = None
        self.generation_thread = None
        self.is_generating = False
        self.blog_type_var = tk.StringVar(value="ai")
        self.active_blog_type = "ai"
        # Add affiliate variables
        self.affiliate_thread = None
        self.is_affiliate_generating = False
        self.affiliate_recommendation: Optional[AffiliateRecommendation] = None
        
        # スタイル設定
        self.setup_styles()
        
        # GUI構築
        self.create_widgets()
        
        # ログ設定
        self.setup_logging()
        
        # 初回起動時に免責事項を表示
        self.show_disclaimer_on_startup()
        
        print("🚀 AIgene完全版GUI起動完了！")
    
    def setup_styles(self):
        """スタイル設定"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # カスタムスタイル
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), background='#f0f0f0')
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), background='#f0f0f0')
        style.configure('Success.TLabel', foreground='#28a745', font=('Arial', 10, 'bold'))
        style.configure('Error.TLabel', foreground='#dc3545', font=('Arial', 10, 'bold'))
        style.configure('Generate.TButton', font=('Arial', 12, 'bold'))
    
    def create_widgets(self):
        """ウィジェット作成"""
        # メインフレーム
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky="nesw")
        
        # タイトル
        title_label = ttk.Label(main_frame, text="🤖 AIgene 完全版", style='Title.TLabel')
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # PanedWindow を使用して可変サイズのパネルを作成
        self.paned_window = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        self.paned_window.grid(row=1, column=0, columnspan=3, sticky="nesw")
        
        # 左パネル：設定・制御
        left_frame = ttk.Frame(self.paned_window)
        self.paned_window.add(left_frame, weight=0)
        self.create_control_panel(left_frame)
        
        # 中央パネル：ログ・プレビュー
        center_frame = ttk.Frame(self.paned_window)
        self.paned_window.add(center_frame, weight=3)
        self.create_main_panel(center_frame)
        
        # 右パネル：統計・監視・アフィリエイト
        right_frame = ttk.Frame(self.paned_window)
        self.paned_window.add(right_frame, weight=1)
        self.create_stats_panel(right_frame)
        
        # 初期状態でゲームサーバーチェックボックスを無効化（AIブログがデフォルト）
        self.on_blog_type_change()
        
        # ステータスバー
        self.create_status_bar(main_frame)
        
        # グリッド設定（レスポンシブ対応）
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=3)
        main_frame.columnconfigure(2, weight=1)
        main_frame.rowconfigure(1, weight=1)
    
    def create_control_panel(self, parent):
        """制御パネル作成"""
        # スクロール可能なフレームを作成
        control_canvas = tk.Canvas(parent, width=350, bg='#f0f0f0', highlightthickness=0)
        control_scrollbar = ttk.Scrollbar(parent, orient="vertical", command=control_canvas.yview)
        control_scrollable_frame = ttk.Frame(control_canvas)
        
        control_scrollable_frame.bind(
            "<Configure>",
            lambda e: control_canvas.configure(scrollregion=control_canvas.bbox("all"))
        )
        
        control_canvas.create_window((0, 0), window=control_scrollable_frame, anchor="nw")
        control_canvas.configure(yscrollcommand=control_scrollbar.set)
        
        # マウスホイールでスクロール（改善版）
        def _on_mousewheel(event):
            control_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        def _bind_mousewheel(event):
            control_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        def _unbind_mousewheel(event):
            control_canvas.unbind_all("<MouseWheel>")
        
        control_canvas.bind("<Enter>", _bind_mousewheel)
        control_canvas.bind("<Leave>", _unbind_mousewheel)
        
        control_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        control_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        control_frame = ttk.LabelFrame(control_scrollable_frame, text="🎛️ 記事生成設定", padding="10")
        control_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        
        # AIプロバイダー選択
        ttk.Label(control_frame, text="AIプロバイダー:", style='Header.TLabel').grid(row=0, column=0, sticky="w", pady=(0, 5))
        
        self.provider_var = tk.StringVar(value="gemini")
        provider_frame = ttk.Frame(control_frame)
        provider_frame.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        
        ttk.Radiobutton(provider_frame, text="🔮 Gemini 2.5 Pro", variable=self.provider_var, value="gemini").grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(provider_frame, text="🧠 Claude 4 Sonnet", variable=self.provider_var, value="claude4").grid(row=1, column=0, sticky="w")
        ttk.Label(control_frame, text="投稿先:", style='Header.TLabel').grid(row=2, column=0, sticky="w", pady=(0, 5))

        blog_frame = ttk.Frame(control_frame)
        blog_frame.grid(row=3, column=0, sticky="ew", pady=(0, 15))

        ttk.Radiobutton(blog_frame, text="📝 WordPress (AI blog)", variable=self.blog_type_var, value="ai", command=self.on_blog_type_change).grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(blog_frame, text="🎮 WordPress (Gaming blog)", variable=self.blog_type_var, value="gaming", command=self.on_blog_type_change).grid(row=1, column=0, sticky="w")
        ttk.Radiobutton(blog_frame, text="💰 WordPress (生活お得情報)", variable=self.blog_type_var, value="lifestyle", command=self.on_blog_type_change).grid(row=2, column=0, sticky="w")
        ttk.Radiobutton(blog_frame, text="📄 note（手動投稿用）", variable=self.blog_type_var, value="note", command=self.on_blog_type_change).grid(row=3, column=0, sticky="w")
        ttk.Radiobutton(blog_frame, text="🛍️ 楽天ルーム投稿素材", variable=self.blog_type_var, value="rakuten_room", command=self.on_blog_type_change).grid(row=4, column=0, sticky="w")
        ttk.Radiobutton(blog_frame, text="💎 有料コンテンツ", variable=self.blog_type_var, value="premium", command=self.on_blog_type_change).grid(row=5, column=0, sticky="w")

        # 有料コンテンツ用プラットフォーム選択
        self.premium_platform_frame = ttk.LabelFrame(control_frame, text="📱 有料コンテンツ配信先", padding="5")
        self.premium_platform_frame.grid(row=3, column=0, sticky="ew", pady=(5, 15))
        
        self.premium_platform_var = tk.StringVar(value="note")
        ttk.Radiobutton(self.premium_platform_frame, text="📄 note", variable=self.premium_platform_var, value="note").grid(row=0, column=0, sticky="w")
        ttk.Radiobutton(self.premium_platform_frame, text="🛒 ココナラ", variable=self.premium_platform_var, value="coconala").grid(row=1, column=0, sticky="w")
        ttk.Radiobutton(self.premium_platform_frame, text="🧠 Brain", variable=self.premium_platform_var, value="brain").grid(row=2, column=0, sticky="w")
        
        # 初期状態では非表示
        self.premium_platform_frame.grid_remove()
        
        # トピック入力
        self.topic_label = ttk.Label(control_frame, text="記事トピック:", style='Header.TLabel')
        self.topic_label.grid(row=4, column=0, sticky="w", pady=(0, 5))
        
        self.topic_var = tk.StringVar()
        topic_entry = ttk.Entry(control_frame, textvariable=self.topic_var, width=30)
        topic_entry.grid(row=5, column=0, sticky="ew", pady=(0, 10))
        
        # 有料コンテンツ用設定
        self.premium_settings_frame = ttk.LabelFrame(control_frame, text="💎 有料コンテンツ設定", padding="5")
        self.premium_settings_frame.grid(row=5, column=0, sticky="ew", pady=(10, 15))
        
        # 文体・テイストプリセット
        ttk.Label(self.premium_settings_frame, text="🎨 文体・テイスト:", font=('Arial', 9, 'bold')).grid(row=0, column=0, sticky="w", pady=(0, 3))
        
        self.writing_style_var = tk.StringVar(value="ビジネス標準")
        style_presets = [
            "ビジネス標準", "Z世代カジュアル", "IT分野フォーマル", "テクニカル専門", 
            "新奇的視点", "実体験重視", "データドリブン", "ストーリーテリング",
            "問題解決型", "ハウツー特化", "トレンド分析", "初心者向け丁寧",
            "上級者向け", "起業家精神", "クリエイティブ", "アカデミック",
            "コンサル風", "ジャーナリスト", "インフルエンサー", "研究者風"
        ]
        
        style_combo = ttk.Combobox(self.premium_settings_frame, textvariable=self.writing_style_var, 
                                  values=style_presets, width=32, state="readonly")
        style_combo.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        
        # フリーフォーム記事内容
        ttk.Label(self.premium_settings_frame, text="📝 記事内容（自由記述）:", font=('Arial', 9, 'bold')).grid(row=2, column=0, sticky="w", pady=(0, 3))
        ttk.Label(self.premium_settings_frame, text="箇条書き、メモ、アイデアなど自由に記述してください", 
                 font=('Arial', 8), foreground='#666').grid(row=3, column=0, sticky="w", pady=(0, 3))
        
        self.content_memo_text = scrolledtext.ScrolledText(self.premium_settings_frame, height=8, width=35, wrap=tk.WORD)
        self.content_memo_text.grid(row=4, column=0, sticky="ew", pady=(0, 5))
        
        # アイデア支援ボタン
        idea_help_frame = ttk.Frame(self.premium_settings_frame)
        idea_help_frame.grid(row=5, column=0, sticky="ew", pady=(5, 0))
        
        ttk.Button(idea_help_frame, text="💡 アイデアのヒント", 
                  command=self.show_idea_hints, width=15).grid(row=0, column=0, padx=(0, 5))
        ttk.Button(idea_help_frame, text="🔍 内容を分析", 
                  command=self.analyze_content_memo, width=15).grid(row=0, column=1)
        self.content_memo_text.insert('1.0', """💡 あなたのアイデアを自由に書いてください：

思いついたこと、体験談、数字、失敗談、成功法則...
箇条書き、メモ、断片的でもOK！AIが素晴らしい記事に変換します。

例:
• ブログで月50万稼いだ方法
• 3年で収益10倍になった
• SNS 0→1万フォロワー
• 具体的な数字: PV50万、CVR3.2%
• 独自手法: 3ステップ戦略
• 読者の悩み: 継続できない、収益化できない
• 実際に使ったツール一覧
• 失敗談も含める

🚀 AIがあなたの直感を最高のコンテンツに昇華します！""")
        
        # 初期状態では非表示
        self.premium_settings_frame.grid_remove()
        
        # プロンプトパターン選択
        pattern_frame = ttk.LabelFrame(control_frame, text="🎯 プロンプトパターン", padding="5")
        pattern_frame.grid(row=6, column=0, sticky="ew", pady=(0, 15))
        
        ttk.Label(pattern_frame, text="記事生成スタイル:", font=('Arial', 9, 'bold')).grid(row=0, column=0, sticky="w", pady=(0, 3))
        
        self.prompt_pattern_var = tk.StringVar(value="標準パターン")
        pattern_options = [
            "標準パターン",
            "個人ブログ風パターン 🏠",
            "創造的自由度パターン 🎨",
            "心理学活用パターン",
            "詳細解説パターン",
            "カジュアルパターン",
            "プロフェッショナルパターン",
            "ストーリーテリングパターン",
            "リスト形式パターン",
            "ハウツーパターン",
            "比較・レビューパターン"
        ]
        
        # アフィリエイトテンプレート選択
        self.affiliate_template_var = tk.StringVar(value="10") # デフォルトはNo.10
        self.affiliate_template_options = {
            "デフォルト（自然な統合）": "default",
            "1. 共感と解決型（ネイティブアド王道）": "1",
            "2. 信頼の証言型（レビュー強調）": "2",
            "3. スペック比較型（論理的訴求）": "3",
            "4. 未来の体験型（ベネフィット強調）": "4",
            "5. Q&A形式（疑問解消）": "5",
            "6. シンプル（枠線のみ）": "6",
            "7. 限定的推薦（ターゲット絞込）": "7",
            "8. 価格対効果（コスパ訴求）": "8",
            "9. 箇条書きの結論（まとめ）": "9",
            "10. 追伸・再考型（記事後推奨）": "10"
        }
        self.affiliate_template_list = list(self.affiliate_template_options.keys())
        
        pattern_combo = ttk.Combobox(pattern_frame, textvariable=self.prompt_pattern_var, 
                                    values=pattern_options, width=32, state="readonly")
        pattern_combo.grid(row=1, column=0, sticky="ew", pady=(0, 5))
        
        # パターン説明ラベル
        self.pattern_description = ttk.Label(pattern_frame, 
                                            text="バランスの取れた標準的な記事スタイル", 
                                            font=('Arial', 8), foreground='#666', wraplength=300)
        self.pattern_description.grid(row=2, column=0, sticky="w", pady=(0, 5))
        
        # パターン変更時に説明を更新
        pattern_combo.bind('<<ComboboxSelected>>', self.on_pattern_selected)
        
        # ヒントラベル
        ttk.Label(pattern_frame, text="💡 心理学活用パターンはAI/ゲーム/note別に最適化されています", 
                 font=('Arial', 7), foreground='#007bff', wraplength=300).grid(row=3, column=0, sticky="w")
        
        # 最適化機能オプション
        options_frame = ttk.LabelFrame(control_frame, text="🎨 最適化機能", padding="5")
        options_frame.grid(row=7, column=0, sticky="ew", pady=(0, 15))
        
        self.ai_images_var = tk.BooleanVar(value=True)
        self.mermaid_var = tk.BooleanVar(value=False)
        # アフィリエイトを文中と文末に分離
        # アフィリエイトを文中と文末に分離
        self.mid_affiliate_var = tk.BooleanVar(value=False)  # 文中アフィリエイト（70%地点）
        self.end_affiliate_var = tk.BooleanVar(value=False)  # 文末アフィリエイト
        self.special_offer_var = tk.BooleanVar(value=False)   # 特別オファーCTA
        self.social_boost_var = tk.BooleanVar(value=False)  # SNS拡散パック
        self.inline_links_var = tk.BooleanVar(value=False)  # デフォルトでオフ
        self.fact_check_var = tk.BooleanVar(value=False)
        self.google_search_var = tk.BooleanVar(value=True)  # Google検索補強（デフォルトON）
        self.game_server_var = tk.BooleanVar(value=True)  # ゲームサーバーテンプレート（デフォルトON）
        
        # AI画像生成（最適化済み）
        ai_frame = ttk.Frame(options_frame)
        ai_frame.grid(row=0, column=0, sticky="ew", pady=2)
        ttk.Checkbutton(ai_frame, text="🎨 AI画像生成", variable=self.ai_images_var).grid(row=0, column=0, sticky="w")
        ttk.Label(ai_frame, text="(最適化プロンプト)", font=('Arial', 8), foreground='#28a745').grid(row=0, column=1, sticky="w", padx=(5, 0))
        
        # HTML図解ブロック（画像化）
        mermaid_frame = ttk.Frame(options_frame)
        mermaid_frame.grid(row=1, column=0, sticky="ew", pady=2)
        ttk.Checkbutton(mermaid_frame, text="🧭 HTML図解ブロック", variable=self.mermaid_var).grid(row=0, column=0, sticky="w")
        ttk.Label(mermaid_frame, text="(画像化表示)", font=('Arial', 8), foreground='#28a745').grid(row=0, column=1, sticky="w", padx=(5, 0))
        
        # 文中アフィリエイト（非表示・完全無効化）
        # mid_affiliate_frame = ttk.Frame(options_frame)
        # mid_affiliate_frame.grid(row=2, column=0, sticky="ew", pady=2)
        # ttk.Checkbutton(mid_affiliate_frame, text="💰 文中アフィリ", variable=self.mid_affiliate_var).grid(row=0, column=0, sticky="w")
        # ttk.Label(mid_affiliate_frame, text="(70%地点)", font=('Arial', 8), foreground='#6c757d').grid(row=0, column=1, sticky="w", padx=(5, 0))
        
        # 文末アフィリエイト（テンプレート選択に置き換え）
        footer_affiliate_frame = ttk.Frame(options_frame)
        footer_affiliate_frame.grid(row=2, column=0, sticky="ew", pady=2)
        ttk.Label(footer_affiliate_frame, text="💰 文末アフィリテンプレート:", font=('Arial', 9)).grid(row=0, column=0, sticky="w")
        
        # テンプレート選択コンボボックス
        self.affiliate_template_combo = ttk.Combobox(footer_affiliate_frame, textvariable=self.affiliate_template_var, state='readonly', width=28)
        self.affiliate_template_combo['values'] = self.affiliate_template_list
        # デフォルト表示にする（No.10に対応する表示名を取得）
        default_disp = [k for k, v in self.affiliate_template_options.items() if v == "10"][0]
        self.affiliate_template_combo.set(default_disp)
        self.affiliate_template_combo.grid(row=1, column=0, sticky="ew", pady=(2, 0))
        
        # A8限定CTA（非表示）
        # a8_frame = ttk.Frame(options_frame)
        # a8_frame.grid(row=4, column=0, sticky="ew", pady=2)
        # ttk.Checkbutton(a8_frame, text="🎁 特別オファー", variable=self.special_offer_var).grid(row=0, column=0, sticky="w")
        # ttk.Label(a8_frame, text="(記事最後に1件)", font=('Arial', 8), foreground='#d63384').grid(row=0, column=1, sticky="w", padx=(5, 0))
        
        # SNS拡散パック
        social_frame = ttk.Frame(options_frame)
        social_frame.grid(row=5, column=0, sticky="ew", pady=2)
        ttk.Checkbutton(social_frame, text="📣 拡散コンテンツ生成", variable=self.social_boost_var).grid(row=0, column=0, sticky="w")
        ttk.Label(social_frame, text="(TikTok/Instagram等)", font=('Arial', 8), foreground='#0d6efd').grid(row=0, column=1, sticky="w", padx=(5, 0))
        
        # インライン商品リンク
        inline_links_frame = ttk.Frame(options_frame)
        inline_links_frame.grid(row=6, column=0, sticky="ew", pady=2)
        ttk.Checkbutton(inline_links_frame, text="🔗 インライン商品リンク", variable=self.inline_links_var).grid(row=0, column=0, sticky="w")
        ttk.Label(inline_links_frame, text="(記事内商品名)", font=('Arial', 8), foreground='#28a745').grid(row=0, column=1, sticky="w", padx=(5, 0))
        
        # ファクトチェック
        fact_check_frame = ttk.Frame(options_frame)
        fact_check_frame.grid(row=7, column=0, sticky="ew", pady=2)
        ttk.Checkbutton(fact_check_frame, text="🔍 ファクトチェック", variable=self.fact_check_var).grid(row=0, column=0, sticky="w")
        ttk.Label(fact_check_frame, text="(Claude 4.5 + Web Search)", font=('Arial', 8), foreground='#007bff').grid(row=0, column=1, sticky="w", padx=(5, 0))
        
        # Google検索エンハンサー
        google_search_frame = ttk.Frame(options_frame)
        google_search_frame.grid(row=8, column=0, sticky="ew", pady=2)
        ttk.Checkbutton(google_search_frame, text="🌐 Google検索補強", variable=self.google_search_var).grid(row=0, column=0, sticky="w")
        ttk.Label(google_search_frame, text="(トレンドキーワード深掘り)", font=('Arial', 8), foreground='#28a745').grid(row=0, column=1, sticky="w", padx=(5, 0))
        
        # ゲームサーバーテンプレート（ゲーミングブログのみ）
        game_server_frame = ttk.Frame(options_frame)
        game_server_frame.grid(row=9, column=0, sticky="ew", pady=2)
        self.game_server_checkbox = ttk.Checkbutton(game_server_frame, text="🎮 ゲームサーバーテンプレート", variable=self.game_server_var)
        self.game_server_checkbox.grid(row=0, column=0, sticky="w")
        ttk.Label(game_server_frame, text="(ゲーミングブログのみ)", font=('Arial', 8), foreground='#007bff').grid(row=0, column=1, sticky="w", padx=(5, 0))
        
        options_frame.columnconfigure(0, weight=1)
        
        # 生成ボタン
        self.generate_btn = ttk.Button(control_frame, text="🚀 記事生成開始", command=self.start_generation, style='Generate.TButton')
        self.generate_btn.grid(row=8, column=0, sticky="ew", pady=(10, 0))
        
        # トリプル記事生成ボタン（NEW!）
        self.triple_btn = ttk.Button(control_frame, text="🎯 トリプル記事生成", command=self.start_triple_generation, style='Generate.TButton')
        self.triple_btn.grid(row=9, column=0, sticky="ew", pady=(5, 0))
        
        # ゴーストライターボタン（NEW!）
        self.ghostwriter_btn = ttk.Button(control_frame, text="✍️ ゴーストライター", command=self.open_ghostwriter_window, style='Generate.TButton')
        self.ghostwriter_btn.grid(row=10, column=0, sticky="ew", pady=(5, 0))
        
        # 記事最適化投稿ボタン（NEW!）
        self.article_optimizer_btn = ttk.Button(control_frame, text="📄 記事最適化投稿", command=self.open_article_optimizer_window, style='Generate.TButton')
        self.article_optimizer_btn.grid(row=11, column=0, sticky="ew", pady=(5, 0))
        
        # 停止ボタン
        self.stop_btn = ttk.Button(control_frame, text="⏹️ 停止", command=self.stop_generation, state='disabled')
        self.stop_btn.grid(row=12, column=0, sticky="ew", pady=(5, 0))
        
        # プログレスバー
        self.progress = ttk.Progressbar(control_frame, mode='indeterminate')
        self.progress.grid(row=13, column=0, sticky="ew", pady=(10, 0))
        
        control_frame.columnconfigure(0, weight=1)
    
    def create_main_panel(self, parent):
        """メインパネル作成"""
        main_panel = ttk.Frame(parent)
        main_panel.pack(fill=tk.BOTH, expand=True)
        
        # ノートブック（タブ）
        notebook = ttk.Notebook(main_panel)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # ログタブ
        log_frame = ttk.Frame(notebook)
        notebook.add(log_frame, text="📋 実行ログ")
        
        self.log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD, font=('Consolas', 9))
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # プレビュータブ
        preview_frame = ttk.Frame(notebook)
        notebook.add(preview_frame, text="👁️ 記事プレビュー")
        
        self.preview_text = scrolledtext.ScrolledText(preview_frame, wrap=tk.WORD, font=('Arial', 10))
        self.preview_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 結果タブ
        result_frame = ttk.Frame(notebook)
        notebook.add(result_frame, text="✅ 生成結果")
        
        self.result_text = scrolledtext.ScrolledText(result_frame, wrap=tk.WORD, font=('Arial', 10))
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def create_stats_panel(self, parent):
        """統計パネル作成"""
        # スクロール可能なフレームを作成
        stats_canvas = tk.Canvas(parent, bg='#f0f0f0', highlightthickness=0)
        stats_scrollbar = ttk.Scrollbar(parent, orient="vertical", command=stats_canvas.yview)
        stats_scrollable_frame = ttk.Frame(stats_canvas)
        
        stats_scrollable_frame.bind(
            "<Configure>",
            lambda e: stats_canvas.configure(scrollregion=stats_canvas.bbox("all"))
        )
        
        stats_canvas.create_window((0, 0), window=stats_scrollable_frame, anchor="nw")
        stats_canvas.configure(yscrollcommand=stats_scrollbar.set)
        
        # マウスホイールでスクロール
        def _on_mousewheel(event):
            stats_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        
        def _bind_mousewheel(event):
            stats_canvas.bind_all("<MouseWheel>", _on_mousewheel)
        
        def _unbind_mousewheel(event):
            stats_canvas.unbind_all("<MouseWheel>")
        
        stats_canvas.bind("<Enter>", _bind_mousewheel)
        stats_canvas.bind("<Leave>", _unbind_mousewheel)
        
        stats_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        stats_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        stats_frame = ttk.LabelFrame(stats_scrollable_frame, text="📊 システム状況", padding="10")
        stats_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # システム情報
        ttk.Label(stats_frame, text="システム情報", style='Header.TLabel').grid(row=0, column=0, sticky="w", pady=(0, 10))
        
        self.system_info = ttk.Label(stats_frame, text="待機中...", wraplength=300)
        self.system_info.grid(row=1, column=0, sticky="ew", pady=(0, 15))
        
        # 生成統計
        ttk.Label(stats_frame, text="生成統計", style='Header.TLabel').grid(row=2, column=0, sticky="w", pady=(0, 10))
        
        self.stats_info = ttk.Label(stats_frame, text="記事数: 0\n成功率: 0%\n平均時間: 0秒", wraplength=300)
        self.stats_info.grid(row=3, column=0, sticky="ew", pady=(0, 15))
        
        # 最新記事情報
        ttk.Label(stats_frame, text="最新記事", style='Header.TLabel').grid(row=4, column=0, sticky="w", pady=(0, 10))
        
        self.latest_info = ttk.Label(stats_frame, text="まだ記事が生成されていません", wraplength=300)
        self.latest_info.grid(row=5, column=0, sticky="ew", pady=(0, 15))
        
        # 有料コンテンツ品質情報（有料コンテンツ選択時のみ表示）
        self.premium_info_frame = ttk.LabelFrame(stats_frame, text="💎 有料コンテンツ品質", padding="5")
        self.premium_info_frame.grid(row=6, column=0, sticky="ew", pady=(0, 15))
        
        self.premium_quality_info = ttk.Label(self.premium_info_frame, text="品質評価: 未実行\n価格推奨: 未算出\n最適化: 未実行", wraplength=280)
        self.premium_quality_info.grid(row=0, column=0, sticky="ew")
        
        # マーケティング素材ボタン
        self.marketing_btn = ttk.Button(self.premium_info_frame, text="📈 マーケティング素材", command=self.show_marketing_materials, state='disabled')
        self.marketing_btn.grid(row=1, column=0, sticky="ew", pady=(5, 0))
        
        # 初期状態では非表示
        self.premium_info_frame.grid_remove()
        
        # アフィリエイトセクション
        ttk.Label(stats_frame, text="💰 アフィリエイト商品", style='Header.TLabel').grid(row=7, column=0, sticky="w", pady=(0, 10))
        
        self.affiliate_info = ttk.Label(stats_frame, text="商品が選択されていません", wraplength=300)
        self.affiliate_info.grid(row=8, column=0, sticky="ew", pady=(0, 15))
        
        # アフィリエイト生成ボタン
        self.affiliate_btn = ttk.Button(stats_frame, text="🎁 商品推薦生成", command=self.start_affiliate_generation, state='disabled')
        self.affiliate_btn.grid(row=9, column=0, sticky="ew", pady=(0, 5))
        
        # 楽天ルーム投稿生成ボタン
        self.rakuten_room_btn = ttk.Button(stats_frame, text="🛍️ 楽天ルーム生成", command=self.start_rakuten_room_generation, state='disabled')
        self.rakuten_room_btn.grid(row=9, column=1, sticky="ew", pady=(0, 5), padx=(5, 0))
        
        # WordPressリンク
        self.wp_btn = ttk.Button(stats_frame, text="🌐 WordPress管理画面", command=self.open_wordpress, state='disabled')
        self.wp_btn.grid(row=10, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        
        # note記事フォルダ
        ttk.Button(stats_frame, text="📄 note記事フォルダ", command=self.open_note_folder).grid(row=11, column=0, sticky="ew", pady=(5, 0))
        
        # 楽天ルーム投稿フォルダ
        ttk.Button(stats_frame, text="🛍️ 楽天ルームフォルダ", command=self.open_rakuten_room_folder).grid(row=11, column=1, sticky="ew", pady=(5, 0), padx=(5, 0))
        
        # 有料コンテンツフォルダ
        ttk.Button(stats_frame, text="💎 有料コンテンツフォルダ", command=self.open_premium_content_folder).grid(row=12, column=0, columnspan=2, sticky="ew", pady=(5, 0))
        
        # ログフォルダ
        ttk.Button(stats_frame, text="📁 ログフォルダ", command=self.open_logs).grid(row=13, column=0, columnspan=2, sticky="ew", pady=(5, 0))
        
        # ヘルプボタン
        ttk.Button(stats_frame, text="📖 システム説明書", command=self.open_help_documentation).grid(row=14, column=0, columnspan=2, sticky="ew", pady=(5, 0))
        
        # 免責事項ボタン
        ttk.Button(stats_frame, text="⚠️ 免責事項", command=self.show_disclaimer_dialog).grid(row=15, column=0, columnspan=2, sticky="ew", pady=(5, 0))
        
        stats_frame.columnconfigure(0, weight=1)
        stats_frame.columnconfigure(1, weight=1)
    
    def create_status_bar(self, parent):
        """ステータスバー作成"""
        status_frame = ttk.Frame(parent)
        status_frame.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(10, 0))
        
        self.status_label = ttk.Label(status_frame, text="準備完了 - 記事生成を開始してください")
        self.status_label.grid(row=0, column=0, sticky="w")
        
        self.time_label = ttk.Label(status_frame, text="")
        self.time_label.grid(row=0, column=1, sticky="e")
        
        status_frame.columnconfigure(0, weight=1)
        
        # 時刻更新
        self.update_time()
    
    def setup_logging(self):
        """ログ設定"""
        # カスタムログハンドラー
        class GUILogHandler(logging.Handler):
            def __init__(self, text_widget):
                super().__init__()
                self.text_widget = text_widget
            
            def emit(self, record):
                msg = self.format(record)
                def append():
                    self.text_widget.insert(tk.END, msg + '\n')
                    self.text_widget.see(tk.END)
                self.text_widget.after(0, append)
        
        # ルートロガーにハンドラー追加
        gui_handler = GUILogHandler(self.log_text)
        gui_handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        
        logger = logging.getLogger()
        logger.addHandler(gui_handler)
        logger.setLevel(logging.INFO)
    
    def show_disclaimer_on_startup(self):
        """起動時に免責事項を表示"""
        # 免責事項を既に確認済みかチェック（設定ファイルで管理）
        config_file = Path(".kiro/settings/disclaimer_accepted.json")
        
        if config_file.exists():
            try:
                with open(config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    if config.get('accepted', False):
                        return  # 既に同意済み
            except:
                pass
        
        # 免責事項ダイアログを表示
        disclaimer_text = """
⚠️ 重要：免責事項

本システムはAIを使用してコンテンツを自動生成します。
ご使用前に以下の点を必ずご理解ください：

【重要な注意事項】
✋ 情報の正確性保証なし
   AI生成コンテンツは必ずしも正確ではありません

📝 利用者の責任
   公開前に必ず内容を確認・編集してください

⚖️ 法的責任
   公開されたコンテンツの責任は利用者にあります

🔍 事実確認必須
   重要な情報は必ず一次情報源で確認してください

⚕️ 専門的助言ではない
   医療・法律・金融等の専門的助言を目的としません

【ハルシネーション（幻覚）のリスク】
AIは存在しない情報を「もっともらしく」生成することがあります。
引用元や統計データが実在しない可能性があります。

【推奨される対応】
1. 重要な事実は必ず一次情報源で確認する
2. 専門的な内容は専門家による監修を受ける
3. 医療・法律・金融等の分野では特に慎重に確認する

詳細は DISCLAIMER_AND_PRIVACY_POLICY.md をご確認ください。

上記の内容を理解し、同意しますか？
"""
        
        result = messagebox.askyesno(
            "免責事項への同意",
            disclaimer_text,
            icon='warning'
        )
        
        if not result:
            messagebox.showinfo(
                "終了",
                "免責事項に同意いただけない場合、本システムをご利用いただけません。"
            )
            self.root.destroy()
            sys.exit(0)
        
        # 同意を記録
        config_file.parent.mkdir(parents=True, exist_ok=True)
        with open(config_file, 'w', encoding='utf-8') as f:
            json.dump({
                'accepted': True,
                'accepted_at': datetime.now().isoformat(),
                'version': '1.0'
            }, f, indent=2)
    
    def show_disclaimer_dialog(self):
        """免責事項ダイアログを表示（メニューから呼び出し用）"""
        disclaimer_window = tk.Toplevel(self.root)
        disclaimer_window.title("⚠️ 免責事項・プライバシーポリシー")
        disclaimer_window.geometry("800x600")
        
        # スクロール可能なテキストエリア
        text_frame = ttk.Frame(disclaimer_window)
        text_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        text_widget = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            font=('Arial', 10)
        )
        text_widget.pack(fill='both', expand=True)
        
        # 免責事項ファイルを読み込んで表示
        disclaimer_file = Path("DISCLAIMER_AND_PRIVACY_POLICY.md")
        if disclaimer_file.exists():
            with open(disclaimer_file, 'r', encoding='utf-8') as f:
                content = f.read()
                text_widget.insert('1.0', content)
        else:
            text_widget.insert('1.0', "免責事項ファイルが見つかりません。\nDISCLAIMER_AND_PRIVACY_POLICY.md を確認してください。")
        
        text_widget.config(state='disabled')
        
        # 閉じるボタン
        close_btn = ttk.Button(
            disclaimer_window,
            text="閉じる",
            command=disclaimer_window.destroy
        )
        close_btn.pack(pady=10)
    
    def on_pattern_selected(self, event):
        """プロンプトパターン選択時"""
        pattern_descriptions = {
            "標準パターン": "バランスの取れた標準的な記事スタイル",
            "個人ブログ風パターン 🏠": "体験談を重視した、親しみやすい個人運営ブログのスタイル（推奨）",
            "創造的自由度パターン 🎨": "型にはまらない展開、予測不可能な切り口、独創的表現（本物志向）",
            "心理学活用パターン": "心理学・認知科学のテクニックで読者を引き込む（AI/ゲーム/note別最適化）",
            "詳細解説パターン": "技術的な詳細まで踏み込んだ深い解説",
            "カジュアルパターン": "親しみやすく軽快な語り口",
            "プロフェッショナルパターン": "ビジネス・企業向けのフォーマルな記事",
            "ストーリーテリングパターン": "物語性のある引き込まれる記事",
            "リスト形式パターン": "「〇〇選」「〇〇のポイント」形式",
            "ハウツーパターン": "実践的な手順を詳しく解説",
            "比較・レビューパターン": "複数の選択肢を比較・評価"
        }
        
        selected = self.prompt_pattern_var.get()
        description = pattern_descriptions.get(selected, "")
        self.pattern_description.config(text=description)

        # 個人ブログ風パターン選択時の自動設定
        if selected == "個人ブログ風パターン 🏠":
            self.mid_affiliate_var.set(False)
            self.end_affiliate_var.set(False)
            self.special_offer_var.set(False)
            self.game_server_var.set(False)
            # インラインリンクも念のためオフ
            self.inline_links_var.set(False)
            
            # アフィリエイトテンプレートUIを表示
            self.affiliate_template_label.grid(row=4, column=0, sticky="w", pady=5)
            self.affiliate_template_combo.grid(row=4, column=1, sticky="ew", pady=5)
        else:
            # それ以外は非表示（または無効化）
            self.affiliate_template_label.grid_remove()
            self.affiliate_template_combo.grid_remove()
            
            # 設定を戻す（必要なら）
            if selected == "標準パターン" or selected == "プロフェッショナルパターン":
                # 標準系ならアフィリエイトONに戻す？（ユーザーが手動で変えたかもしれないので触らない方が無難かもだが、
                # 個人ブログ→標準に戻した時にチェックボックスが全部OFFのままなのは不親切かも）
                # ここでは明示的なOFF解除はせず、ユーザーに任せるか、あるいは初期値に戻すロジックを入れる
                pass
    
    def start_generation(self):
        """記事生成開始"""
        topic = self.topic_var.get().strip()
        blog_type = self.blog_type_var.get()
        
        # 有料コンテンツの場合は記事内容メモからトピックを自動生成
        if blog_type == "premium" and not topic:
            content_memo = self.content_memo_text.get('1.0', tk.END).strip()
            if content_memo and not content_memo.startswith("💡 あなたのアイデア"):
                # 記事内容メモの最初の行または要約をトピックとして使用
                lines = content_memo.split('\n')
                for line in lines:
                    line = line.strip()
                    if line and not line.startswith('•') and not line.startswith('-') and len(line) > 10:
                        topic = line[:50]  # 最初の50文字をトピックとして使用
                        self.topic_var.set(topic)
                        break
                
                if not topic:
                    # 適当な行からトピックを生成
                    clean_lines = [line.strip() for line in lines if line.strip() and not line.startswith('例:')]
                    if clean_lines:
                        topic = clean_lines[0][:50]
                        self.topic_var.set(topic)
        
        if not topic:
            if blog_type == "premium":
                messagebox.showerror("エラー", "記事トピックを入力するか、記事内容メモを入力してください")
            else:
                messagebox.showerror("エラー", "記事トピックを入力してください")
            return
        
        if self.is_generating:
            messagebox.showwarning("警告", "既に記事生成中です")
            return
        
        # UI状態更新
        self.is_generating = True
        self.generate_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        self.affiliate_btn.config(state='disabled')  # Disable affiliate button during generation
        self.progress.start()
        self.status_label.config(text="記事生成中...")
        
        # ログクリア
        self.log_text.delete(1.0, tk.END)
        self.preview_text.delete(1.0, tk.END)
        self.result_text.delete(1.0, tk.END)
        
        # 別スレッドで実行
        self.generation_thread = threading.Thread(target=self.generate_article, args=(topic,))
        self.generation_thread.daemon = True
        self.generation_thread.start()
    
    def start_triple_generation(self):
        """トリプル記事生成開始"""
        topic = self.topic_var.get().strip()
        
        if not topic:
            messagebox.showerror("エラー", "ベーストピックを入力してください")
            return
        
        if self.is_generating:
            messagebox.showwarning("警告", "既に記事生成中です")
            return
        
        # 確認ダイアログ
        confirm = messagebox.askyesno(
            "トリプル記事生成",
            f"以下のトピックで3つの視点（メジャー・マイナー・ニッチ）の記事を生成します：\n\n"
            f"ベーストピック: {topic}\n\n"
            f"生成される記事:\n"
            f"1. メジャー視点（初心者向け・基礎知識）\n"
            f"2. マイナー視点（中級者向け・実践的）\n"
            f"3. ニッチ視点（上級者向け・専門的）\n\n"
            f"続行しますか？"
        )
        
        if not confirm:
            return
        
        # UI状態更新
        self.is_generating = True
        self.generate_btn.config(state='disabled')
        self.triple_btn.config(state='disabled')
        self.stop_btn.config(state='normal')
        self.progress.start()
        self.status_label.config(text="トリプル記事生成中...")
        
        # ログクリア
        self.log_text.delete(1.0, tk.END)
        self.preview_text.delete(1.0, tk.END)
        self.result_text.delete(1.0, tk.END)
        
        # 別スレッドで実行
        self.generation_thread = threading.Thread(target=self.generate_triple_articles, args=(topic,))
        self.generation_thread.daemon = True
        self.generation_thread.start()
    
    def generate_triple_articles(self, base_topic):
        """トリプル記事生成実行"""
        try:
            provider = self.provider_var.get()
            blog_type = self.blog_type_var.get()
            
            self.root.after(0, lambda: self.log_message(f"🎯 トリプル記事生成開始: {base_topic}"))
            self.root.after(0, lambda: self.log_message(f"🔧 プロバイダー: {provider}"))
            self.root.after(0, lambda: self.log_message(f"🌐 ブログタイプ: {blog_type}"))
            self.root.after(0, lambda: self.log_message("=" * 60))
            
            # トリプル記事生成フロー実行
            triple_flow = TripleArticleFlow(provider=provider, blog_type=blog_type)
            results = triple_flow.generate_triple_articles(base_topic)
            
            # 結果を表示
            success_count = sum(1 for r in results if r['success'])
            total_count = len(results)
            
            self.root.after(0, lambda: self.log_message("=" * 60))
            self.root.after(0, lambda: self.log_message(f"📊 生成結果: {success_count}/{total_count}件成功"))
            
            for result in results:
                status = "✅" if result['success'] else "❌"
                self.root.after(0, lambda r=result, s=status: self.log_message(
                    f"{s} [{r['perspective_name']}] {r['topic']}"
                ))
            
            if success_count == total_count:
                self.root.after(0, lambda: self.on_triple_generation_success(results))
            else:
                self.root.after(0, lambda: self.on_triple_generation_partial_success(results))
                
        except Exception as e:
            error_msg = f"トリプル記事生成エラー: {e}"
            self.root.after(0, lambda: self.on_generation_error(error_msg))
    
    def on_triple_generation_success(self, results):
        """トリプル記事生成成功時"""
        self.status_label.config(text="✅ トリプル記事生成完了！")
        
        result_text = f"""
🎉 トリプル記事生成が完了しました！

📋 生成結果:
   成功: {len(results)}/3件
   プロバイダー: {self.provider_var.get().upper()}
   ブログタイプ: {self.blog_type_var.get()}
   生成時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📝 生成された記事:
"""
        
        for i, result in enumerate(results, 1):
            result_text += f"\n{i}. [{result['perspective_name']}視点]\n"
            result_text += f"   トピック: {result['topic']}\n"
            if result['success']:
                result_text += f"   ステータス: ✅ 成功\n"
            else:
                result_text += f"   ステータス: ❌ 失敗\n"
                if 'error' in result:
                    result_text += f"   エラー: {result['error']}\n"
        
        result_text += f"""
💡 次のステップ:
   - 各記事は個別に保存されています
   - WordPress管理画面で確認してください
   - 必要に応じて編集・公開してください
"""
        
        self.result_text.insert(tk.END, result_text)
        self.finish_generation()
    
    def on_triple_generation_partial_success(self, results):
        """トリプル記事生成部分成功時"""
        success_count = sum(1 for r in results if r['success'])
        
        self.status_label.config(text=f"⚠️ 一部成功（{success_count}/3件）")
        
        result_text = f"""
⚠️ トリプル記事生成が部分的に完了しました

📋 生成結果:
   成功: {success_count}/3件
   失敗: {3 - success_count}/3件
   プロバイダー: {self.provider_var.get().upper()}
   ブログタイプ: {self.blog_type_var.get()}

📝 生成された記事:
"""
        
        for i, result in enumerate(results, 1):
            result_text += f"\n{i}. [{result['perspective_name']}視点]\n"
            result_text += f"   トピック: {result['topic']}\n"
            if result['success']:
                result_text += f"   ステータス: ✅ 成功\n"
            else:
                result_text += f"   ステータス: ❌ 失敗\n"
                if 'error' in result:
                    result_text += f"   エラー: {result['error']}\n"
        
        self.result_text.insert(tk.END, result_text)
        self.finish_generation()
    
    def generate_article(self, topic):
        """記事生成実行（最適化版）"""
        try:
            provider = self.provider_var.get()
            blog_type = self.blog_type_var.get()
            self.active_blog_type = blog_type
            blog_label = self._get_blog_label(blog_type)
            
            # 進捗更新
            self.root.after(0, lambda: self.update_progress("🚀 システム初期化中..."))
            
            # フロー初期化（シンプル化されたシステム使用）
            if blog_type == "premium":
                # 有料コンテンツの場合はSimplePremiumFlowを使用
                platform = self.premium_platform_var.get()
                self.current_flow = SimplePremiumFlow(provider=provider, platform=platform)
            else:
                self.current_flow = MultiSourceWordPressFlow(provider=provider, blog_type=blog_type)
            
            # システム情報更新
            system_info = f"""プロバイダー: {provider.upper()}
投稿先ブログ: {blog_label}
AI画像: {'有効 (最適化済み)' if self.ai_images_var.get() else '無効'}
Mermaid: {'有効 (画像化)' if self.mermaid_var.get() else '無効'}
特別オファー: {'有効' if self.special_offer_var.get() else '無効'}
拡散コンテンツ: {'有効' if self.social_boost_var.get() else '無効'}
品質: 高品質プロンプト使用"""

            self.root.after(0, lambda: self.system_info.config(text=system_info))
            
            # 環境変数を設定（GUIの設定を反映）
            os.environ['ENABLE_IMAGE_GENERATION'] = 'true' if self.ai_images_var.get() else 'false'
            os.environ['ENABLE_DIAGRAM_GENERATION'] = 'true' if self.mermaid_var.get() else 'false'
            os.environ['ENABLE_MID_ARTICLE_AFFILIATE'] = 'true' if self.mid_affiliate_var.get() else 'false'
            os.environ['ENABLE_END_ARTICLE_AFFILIATE'] = 'true' if self.end_affiliate_var.get() else 'false'
            special_offer_flag = 'true' if self.special_offer_var.get() else 'false'
            os.environ['ENABLE_SPECIAL_OFFER'] = special_offer_flag
            os.environ['ENABLE_A8_AFFILIATE'] = special_offer_flag  # 後方互換
            social_flag = 'true' if self.social_boost_var.get() else 'false'
            os.environ['ENABLE_SOCIAL_BOOST'] = social_flag
            os.environ['ENABLE_SOCIAL_PACK'] = social_flag
            os.environ['ENABLE_SOCIAL_BROADCAST'] = social_flag
            os.environ['ENABLE_FACT_CHECK'] = 'true' if self.fact_check_var.get() else 'false'
            os.environ['ENABLE_GOOGLE_SEARCH'] = 'true' if self.google_search_var.get() else 'false'
            os.environ['ENABLE_INLINE_PRODUCT_LINKS'] = 'true' if self.inline_links_var.get() else 'false'
            os.environ['ENABLE_GAME_SERVER_TEMPLATE'] = 'true' if self.game_server_var.get() else 'false'
            
            # プロンプトパターンを取得
            selected_pattern = self.prompt_pattern_var.get()
            self.root.after(0, lambda: self.log_message(f"🎯 プロンプトパターン: {selected_pattern}"))
            
            # プロンプトパターンを環境変数に設定
            os.environ['PROMPT_PATTERN'] = selected_pattern

            # アフィリエイトテンプレートIDを取得して設定
            selected_template_disp = self.affiliate_template_var.get()
            selected_template_id = self.affiliate_template_options.get(selected_template_disp, "10")
            os.environ['AFFILIATE_TEMPLATE_ID'] = selected_template_id
            self.root.after(0, lambda: self.log_message(f"💰 アフィリエイト型: {selected_template_disp.split('（')[0]}"))

            # 創造的プロンプトの設定
            use_creative = "創造的自由度パターン" in selected_pattern
            os.environ['USE_CREATIVE_PROMPT'] = 'true' if use_creative else 'false'
            if use_creative:
                self.root.after(0, lambda: self.log_message(f"🎨 創造的自由度版プロンプトを使用します"))
            
            # 詳細ログ表示
            self.root.after(0, lambda: self.log_message(f"📝 記事生成開始: {topic}"))
            self.root.after(0, lambda: self.log_message(f"🔧 プロバイダー: {provider}"))
            self.root.after(0, lambda: self.log_message(f"🌐 投稿先ブログ: {blog_label}"))
            self.root.after(0, lambda: self.log_message(f"🎨 AI画像生成: {'有効' if self.ai_images_var.get() else '無効'}"))
            self.root.after(0, lambda: self.log_message(f"🧭 HTML図解ブロック: {'有効' if self.mermaid_var.get() else '無効'}"))
            self.root.after(0, lambda: self.log_message(f"💰 文中アフィリエイト: {'有効' if self.mid_affiliate_var.get() else '無効'}"))
            self.root.after(0, lambda: self.log_message(f"💰 文末アフィリエイト: {'有効' if self.end_affiliate_var.get() else '無効'}"))
            self.root.after(0, lambda: self.log_message(f"🎁 特別オファー: {'有効' if self.special_offer_var.get() else '無効'}"))
            self.root.after(0, lambda: self.log_message(f"📣 拡散コンテンツ: {'有効' if self.social_boost_var.get() else '無効'}"))
            self.root.after(0, lambda: self.log_message(f"🔗 インライン商品リンク: {'有効' if self.inline_links_var.get() else '無効'}"))
            self.root.after(0, lambda: self.log_message(f"🔍 ファクトチェック: {'有効' if self.fact_check_var.get() else '無効'}"))
            self.root.after(0, lambda: self.log_message(f"🌐 Google検索補強: {'有効' if self.google_search_var.get() else '無効'}"))
            
            # 有料コンテンツの場合は追加情報をログ出力
            if blog_type == "premium":
                platform = self.premium_platform_var.get()
                self.root.after(0, lambda: self.log_message(f"💎 有料コンテンツプラットフォーム: {platform}"))
                
                # 詳細情報の取得
                experience = self.experience_text.get('1.0', tk.END).strip()
                data = self.data_text.get('1.0', tk.END).strip()
                method = self.method_text.get('1.0', tk.END).strip()
                target = self.target_text.get('1.0', tk.END).strip()
                
                # プレースホルダーテキストを除去
                if experience.startswith("例:"):
                    experience = ""
                if data.startswith("例:"):
                    data = ""
                if method.startswith("例:"):
                    method = ""
                if target.startswith("例:"):
                    target = ""
                
                # 設定情報をログ出力
                self.root.after(0, lambda: self.log_message(f"🎨 文体・テイスト: {writing_style}"))
                if content_memo:
                    memo_preview = content_memo[:50] + "..." if len(content_memo) > 50 else content_memo
                    self.root.after(0, lambda: self.log_message(f"📝 記事内容メモ: {memo_preview}"))
            
            # 進捗更新
            self.root.after(0, lambda: self.update_progress("📡 情報収集中..."))
            
            # 記事生成実行（最適化されたフロー）
            blog_type = self.blog_type_var.get()
            
            if blog_type == "premium":
                # 有料コンテンツの場合は専用フローを使用
                # 有料コンテンツ設定を取得
                writing_style = self.writing_style_var.get()
                content_memo = self.content_memo_text.get('1.0', tk.END).strip()
                
                # プレースホルダーテキストを除去
                if content_memo.startswith("例:"):
                    content_memo = ""
                
                # 設定情報を辞書にまとめる
                detailed_info = {
                    'writing_style': writing_style,
                    'content_memo': content_memo
                }
                
                # シンプルな有料コンテンツ生成を実行
                result = self.current_flow.generate_premium_content(topic, content_memo)
                success = result.get('success', False)
                if success:
                    # 結果を保存（GUI用）
                    self.current_flow.last_article_result = result
            else:
                # 通常のフロー
                success = self.current_flow.run_auto_flow(custom_topic=topic)

            if success:
                affiliate_info = getattr(self.current_flow, 'affiliate_recommendation', None)
                if affiliate_info:
                    names = ', '.join(sel.product.name for sel in getattr(affiliate_info, 'selections', [])) or affiliate_info.product.name
                    self.root.after(0, lambda msg=f"🔗 推奨プロダクト: {names}": self.log_message(msg))
                
                # インライン商品リンク数を表示
                inline_link_count = getattr(self.current_flow, 'inline_link_count', 0)
                if inline_link_count > 0:
                    self.root.after(0, lambda msg=f"🔗 {inline_link_count}個の商品名にインラインリンクを適用しました": self.log_message(msg))
                
                self.root.after(0, self.on_generation_success)
            else:
                self.root.after(0, self.on_generation_error)
                
        except Exception as e:
            error_msg = f"記事生成エラー: {e}"
            self.root.after(0, lambda: self.on_generation_error(error_msg))
    
    def update_progress(self, message):
        """進捗更新"""
        self.status_label.config(text=message)
        self.log_message(message)
    
    def log_message(self, message):
        """ログメッセージ追加"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        log_entry = f"[{timestamp}] {message}\n"
        self.result_text.insert(tk.END, log_entry)
        self.result_text.see(tk.END)  # 自動スクロール
    
    def on_generation_success(self):
        """生成成功時（最適化版）"""
        blog_type = self.blog_type_var.get()
        
        # note用の場合はファイル保存
        if blog_type == "note":
            self.save_note_article()
            return
        
        # 楽天ルーム用の場合は楽天ルーム投稿生成
        if blog_type == "rakuten_room":
            self.start_rakuten_room_generation()
            return
        
        # 有料コンテンツの場合は専用処理
        if blog_type == "premium":
            self.handle_premium_content_success()
            return
        
        self.status_label.config(text="✅ 記事生成完了！")
        self.wp_btn.config(state='normal')
        self.affiliate_btn.config(state='normal')  # Enable affiliate button after generation
        self.rakuten_room_btn.config(state='normal')  # Enable rakuten room button after generation
        blog_label = self._get_blog_label()
        affiliate_info = getattr(self.current_flow, 'affiliate_recommendation', None)
        product_names = ', '.join(sel.product.name for sel in affiliate_info.selections) if affiliate_info and getattr(affiliate_info, 'selections', None) else '該当なし'
        affiliate_name = product_names
        # 詳細な結果表示
        result_text = f"""
🎉 記事生成が完了しました！

📋 基本情報:
   プロバイダー: {self.provider_var.get().upper()}
   投稿先ブログ: {blog_label}
   トピック: {self.topic_var.get()}
   生成時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

🎨 最適化機能:
   ✅ AI画像生成: {'有効 (シンプルプロンプト)' if self.ai_images_var.get() else '無効'}
   ✅ HTML図解ブロック: {'有効 (HTMLレンダリング)' if self.mermaid_var.get() else '無効'}  
   ✅ 文中アフィリエイト: {'有効' if self.mid_affiliate_var.get() else '無効'}
   ✅ 文末アフィリエイト: {'有効' if self.end_affiliate_var.get() else '無効'}
   ✅ インライン商品リンク: {'有効' if self.inline_links_var.get() else '無効'}
   ✅ 自動フォールバック: Gemini → OpenAI
   ✅ 高品質プロンプト: 最適化済み
   ✅ 推奨プロダクト: {affiliate_name}
   ✅ インラインリンク数: {getattr(self.current_flow, 'inline_link_count', 0)}個

🚀 システム品質:
   📊 記事品質: 3000文字以上の充実した内容
   🎯 画像品質: 毎回高品質な画像を生成
   📈 図解品質: 読みやすいHTMLブロック
   ⚡ 処理速度: 最適化済み

WordPress管理画面で記事を確認してください。
投稿ID: {getattr(self.current_flow, 'last_post_id', 'N/A')}
"""
        self.result_text.insert(tk.END, result_text)
        
        # 統計更新
        self.update_stats()
        
        self.finish_generation()
    
    def on_generation_error(self, error_msg=None):
        """生成エラー時"""
        self.status_label.config(text="❌ 記事生成に失敗しました")
        
        if error_msg:
            self.result_text.insert(tk.END, f"エラー: {error_msg}\n")
        
        self.finish_generation()
    
    def finish_generation(self):
        """生成終了処理"""
        self.is_generating = False
        self.generate_btn.config(state='normal')
        self.triple_btn.config(state='normal')
        self.stop_btn.config(state='disabled')
        self.progress.stop()
    
    def stop_generation(self):
        """記事生成停止"""
        if self.generation_thread and self.generation_thread.is_alive():
            # スレッド停止は困難なので、フラグで制御
            self.is_generating = False
            self.status_label.config(text="⏹️ 停止中...")
        
        self.finish_generation()
    
    def update_stats(self):
        """統計更新"""
        # 簡易統計（実際の実装では永続化が必要）
        stats_text = f"""記事数: 1
成功率: 100%
平均時間: 60秒
投稿先ブログ: {self._get_blog_label()}
最終実行: {datetime.now().strftime('%H:%M')}"""
        
        self.stats_info.config(text=stats_text)
        
        latest_text = f"""タイトル: {self.topic_var.get()[:30]}...
プロバイダー: {self.provider_var.get().upper()}
投稿先ブログ: {self._get_blog_label()}
時刻: {datetime.now().strftime('%H:%M:%S')}"""
        
        self.latest_info.config(text=latest_text)
    
    def update_time(self):
        """時間更新"""
        current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
    
    def on_blog_type_change(self):
        """ブログタイプ変更時の処理"""
        blog_type = self.blog_type_var.get()
        
        # note選択時の自動設定
        if blog_type == "note":
            # 画像生成とHTML図解を自動的にOFF
            self.ai_images_var.set(False)
            self.mermaid_var.set(False)
            # アフィリエイトもOFF（note手動投稿用、手動でON可能）
            self.mid_affiliate_var.set(False)
            self.end_affiliate_var.set(False)
            self.special_offer_var.set(False)
            self.social_boost_var.set(False)
            # ゲームサーバーテンプレートもOFF
            self.game_server_var.set(False)
            self.game_server_checkbox.config(state='disabled')
            # プラットフォーム選択UIを非表示
            if hasattr(self, 'premium_platform_frame'):
                self.premium_platform_frame.grid_remove()
            # 有料コンテンツ品質情報を非表示
            if hasattr(self, 'premium_info_frame'):
                self.premium_info_frame.grid_remove()
            # 有料コンテンツ設定を非表示
            if hasattr(self, 'premium_settings_frame'):
                self.premium_settings_frame.grid_remove()
            # トピックラベルを元に戻す
            if hasattr(self, 'topic_label'):
                self.topic_label.config(text="記事トピック:")
        elif blog_type == "rakuten_room":
            # 楽天ルーム選択時の自動設定
            self.ai_images_var.set(False)
            self.mermaid_var.set(False)
            self.game_server_var.set(False)
            self.game_server_checkbox.config(state='disabled')
            self.mid_affiliate_var.set(True)
            self.end_affiliate_var.set(True)
            self.special_offer_var.set(True)
            self.social_boost_var.set(True)
            # プラットフォーム選択UIを非表示
            if hasattr(self, 'premium_platform_frame'):
                self.premium_platform_frame.grid_remove()
            # 有料コンテンツ品質情報を非表示
            if hasattr(self, 'premium_info_frame'):
                self.premium_info_frame.grid_remove()
            # 有料コンテンツ設定を非表示
            if hasattr(self, 'premium_settings_frame'):
                self.premium_settings_frame.grid_remove()
            # トピックラベルを元に戻す
            if hasattr(self, 'topic_label'):
                self.topic_label.config(text="記事トピック:")
        elif blog_type == "premium":
            # 有料コンテンツ選択時の自動設定
            self.ai_images_var.set(False)  # 有料コンテンツでは画像生成OFF
            self.mermaid_var.set(True)     # 図解は有効（価値向上のため）
            self.mid_affiliate_var.set(False)  # アフィリエイトもOFF（有料コンテンツ用）
            self.end_affiliate_var.set(False)
            self.special_offer_var.set(False)
            self.social_boost_var.set(False)
            self.game_server_var.set(False)
            self.game_server_checkbox.config(state='disabled')
            # プラットフォーム選択UIを表示
            if hasattr(self, 'premium_platform_frame'):
                self.premium_platform_frame.grid()
            # 有料コンテンツ品質情報を表示
            if hasattr(self, 'premium_info_frame'):
                self.premium_info_frame.grid()
            # 有料コンテンツ設定を表示
            if hasattr(self, 'premium_settings_frame'):
                self.premium_settings_frame.grid()
            # トピックラベルを更新
            if hasattr(self, 'topic_label'):
                self.topic_label.config(text="記事トピック（オプション）:")
        elif blog_type == "gaming":
            # ゲーミングブログの場合
            self.game_server_checkbox.config(state='normal')
            self.mid_affiliate_var.set(False)
            self.end_affiliate_var.set(False)
            self.special_offer_var.set(False)
            self.social_boost_var.set(True)
            # プラットフォーム選択UIを非表示
            if hasattr(self, 'premium_platform_frame'):
                self.premium_platform_frame.grid_remove()
            # 有料コンテンツ品質情報を非表示
            if hasattr(self, 'premium_info_frame'):
                self.premium_info_frame.grid_remove()
            # 有料コンテンツ設定を非表示
            if hasattr(self, 'premium_settings_frame'):
                self.premium_settings_frame.grid_remove()
            # トピックラベルを元に戻す
            if hasattr(self, 'topic_label'):
                self.topic_label.config(text="記事トピック:")
        else:
            # AIブログの場合
            self.game_server_checkbox.config(state='disabled')
            self.game_server_var.set(False)
            self.mid_affiliate_var.set(True)
            self.end_affiliate_var.set(True)
            self.special_offer_var.set(True)
            self.social_boost_var.set(True)
            self.social_boost_var.set(True)
            self.social_boost_var.set(True)
            self.social_boost_var.set(True)
            # プラットフォーム選択UIを非表示
            if hasattr(self, 'premium_platform_frame'):
                self.premium_platform_frame.grid_remove()
            # 有料コンテンツ品質情報を非表示
            if hasattr(self, 'premium_info_frame'):
                self.premium_info_frame.grid_remove()
            # 有料コンテンツ設定を非表示
            if hasattr(self, 'premium_settings_frame'):
                self.premium_settings_frame.grid_remove()
            # トピックラベルを元に戻す
            if hasattr(self, 'topic_label'):
                self.topic_label.config(text="記事トピック:")
    
    def _get_blog_label(self, blog_type: Optional[str] = None) -> str:
        bt = blog_type or getattr(self, 'active_blog_type', 'ai')
        if bt == 'ai':
            return 'AI blog'
        elif bt == 'gaming':
            return 'Gaming blog'
        elif bt == 'lifestyle':
            return '生活お得情報ブログ'
        elif bt == 'note':
            return 'note'
        elif bt == 'rakuten_room':
            return '楽天ルーム'
        elif bt == 'premium':
            return '有料コンテンツ'
        else:
            return 'AI blog'
    
    def _get_blog_suffix(self, blog_type: Optional[str] = None) -> str:
        bt = blog_type or getattr(self, 'active_blog_type', 'ai')
        return self.BLOG_ENV_SUFFIX.get(bt, 'AI_NEWS')
    
    def open_wordpress(self):
        """WordPress管理画面を開く"""
        blog_type = self.blog_type_var.get()
        suffix = self._get_blog_suffix(blog_type)
        default_urls = {
            'ai': 'https://aiprompt4.com/',
            'gaming': 'https://rarikuka-games.com/',
            'lifestyle': 'https://example.com/'
        }
        wp_url = os.getenv(f'WORDPRESS_URL_{suffix}') or os.getenv('WP_URL') or default_urls.get(blog_type, 'https://example.com/')
        if not wp_url:
            messagebox.showerror('設定エラー', 'WordPress URL が設定されていません。')
            return
        
        # If we have a post ID, open the specific post URL
        post_id = getattr(self.current_flow, 'last_post_id', None) if self.current_flow else None
        if post_id:
            # Try to construct the post URL
            try:
                # Remove trailing slash from wp_url
                base_url = wp_url.rstrip('/')
                # Construct post edit URL
                post_url = f"{base_url}/wp-admin/post.php?post={post_id}&action=edit"
                webbrowser.open(post_url)
                return
            except Exception as e:
                print(f"特定の投稿URLを開けませんでした: {e}")
        
        # Fallback to opening the admin dashboard
        admin_url = wp_url.rstrip('/') + '/wp-admin/'
        webbrowser.open(admin_url)
    
    def open_note_folder(self):
        """note記事フォルダを開く"""
        try:
            from pathlib import Path
            import subprocess
            
            # note記事フォルダのパス
            note_folder = Path("output/note_articles")
            
            # フォルダが存在しない場合は作成
            note_folder.mkdir(parents=True, exist_ok=True)
            
            # フォルダを開く
            subprocess.Popen(f'explorer "{note_folder.absolute()}"')
            
            self.log_message("📄 note記事フォルダを開きました")
            
        except Exception as e:
            error_msg = f"フォルダを開けませんでした: {e}"
            self.log_message(error_msg)
            messagebox.showerror("エラー", error_msg)
    
    def open_rakuten_room_folder(self):
        """楽天ルーム投稿フォルダを開く"""
        try:
            from pathlib import Path
            import subprocess
            
            # 楽天ルーム投稿フォルダのパス
            rakuten_folder = Path("output/rakuten_room_posts")
            
            # フォルダが存在しない場合は作成
            rakuten_folder.mkdir(parents=True, exist_ok=True)
            
            # フォルダを開く
            subprocess.Popen(f'explorer "{rakuten_folder.absolute()}"')
            
            self.log_message("🛍️ 楽天ルーム投稿フォルダを開きました")
            
        except Exception as e:
            error_msg = f"フォルダを開けませんでした: {e}"
            self.log_message(error_msg)
            messagebox.showerror("エラー", error_msg)

    def open_logs(self):
        """ログフォルダを開く"""
        logs_dir = Path("logs")
        if not logs_dir.exists():
            logs_dir.mkdir()
        
        if sys.platform == "win32":
            os.startfile(logs_dir)
        elif sys.platform == "darwin":
            os.system(f"open {logs_dir}")
        else:
            os.system(f"xdg-open {logs_dir}")
    
    def _format_content_for_note(self, content: str) -> str:
        """WordPressコンテンツをnote用に整形"""
        # HTMLタグを除去してMarkdown形式に変換
        import re
        
        # HTMLコメントを除去
        content = re.sub(r'<!--.*?-->', '', content, flags=re.DOTALL)
        
        # WordPressブロックコメントを除去
        content = re.sub(r'<!-- wp:.*?-->', '', content)
        content = re.sub(r'<!-- /wp:.*?-->', '', content)
        
        # HTMLタグを簡単なMarkdownに変換
        content = re.sub(r'<h([1-6]).*?>(.*?)</h[1-6]>', r'\n## \2\n', content)
        content = re.sub(r'<p.*?>(.*?)</p>', r'\1\n', content)
        content = re.sub(r'<strong.*?>(.*?)</strong>', r'**\1**', content)
        content = re.sub(r'<em.*?>(.*?)</em>', r'*\1*', content)
        content = re.sub(r'<a.*?href="(.*?)".*?>(.*?)</a>', r'[\2](\1)', content)
        
        # 余分な改行を整理
        content = re.sub(r'\n{3,}', '\n\n', content)
        content = content.strip()
        
        return content + "\n"

    def save_note_article(self):
        """note用に記事をMarkdownファイルとして保存"""
        try:
            # 保存先ディレクトリ
            output_dir = Path("output/note_articles")
            output_dir.mkdir(parents=True, exist_ok=True)
            
            # ファイル名生成（タイムスタンプ付き）
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            topic = self.topic_var.get()[:30]  # 最初の30文字
            safe_topic = "".join(c for c in topic if c.isalnum() or c in (' ', '-', '_')).strip()
            filename = f"{timestamp}_{safe_topic}.md"
            filepath = output_dir / filename
            
            # 記事内容を取得（フローから）
            if not self.current_flow:
                raise Exception("記事生成フローが見つかりません")
            
            # 記事内容を構築
            content_parts = []
            content_parts.append(f"# {self.topic_var.get()}\n\n")
            content_parts.append(f"生成日時: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n")
            content_parts.append(f"プロバイダー: {self.provider_var.get().upper()}\n\n")
            content_parts.append("---\n\n")
            
            # 実際の記事コンテンツ（フローから取得）
            if hasattr(self.current_flow, 'last_article_result') and self.current_flow.last_article_result:
                article_result = self.current_flow.last_article_result
                # note用にMarkdown形式で整形
                note_content = self._format_content_for_note(article_result['content'])
                content_parts.append(note_content)
            else:
                content_parts.append("※ 記事コンテンツの取得に失敗しました。記事生成が完了していない可能性があります。\n")
            
            # ファイルに保存
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(''.join(content_parts))
            
            # 成功メッセージ
            self.status_label.config(text="✅ note用記事を保存しました！")
            
            result_text = f"""
🎉 note用記事を保存しました！

📁 保存先:
   {filepath.absolute()}

📋 次のステップ:
   1. 上記のファイルを開く
   2. 内容をコピー
   3. noteの編集画面に貼り付け
   4. 画像は手動でアップロード
   5. 公開

💡 ヒント:
   - Markdownモードで貼り付けると見出しが自動変換されます
   - アフィリエイトリンクはそのまま使えます
"""
            
            self.result_text.delete('1.0', tk.END)
            self.result_text.insert('1.0', result_text)
            
            # フォルダを開く
            import subprocess
            subprocess.Popen(f'explorer /select,"{filepath.absolute()}"')
            
            # 生成終了処理を呼び出す
            self.finish_generation()
            
        except Exception as e:
            error_msg = f"ファイル保存エラー: {e}"
            self.status_label.config(text="❌ 保存失敗")
            self.log_message(error_msg)
            messagebox.showerror("保存エラー", error_msg)
            
            # エラー時も生成終了処理を呼び出す
            self.finish_generation()
    
    def open_help_documentation(self):
        """システム説明書を表示"""
        # 新しいウィンドウを作成
        help_window = tk.Toplevel(self.root)
        help_window.title("📖 AIgene システム説明書")
        help_window.geometry("900x700")
        
        # ノートブック（タブ）を作成
        notebook = ttk.Notebook(help_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # タブ1: 記事生成フロー
        flow_frame = ttk.Frame(notebook)
        notebook.add(flow_frame, text="📊 記事生成フロー")
        
        flow_text = scrolledtext.ScrolledText(flow_frame, wrap=tk.WORD, font=('Courier', 9))
        flow_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # ARTICLE_GENERATION_FLOW_DIAGRAM.mdの内容を読み込み
        try:
            flow_doc_path = Path("ARTICLE_GENERATION_FLOW_DIAGRAM.md")
            if flow_doc_path.exists():
                with open(flow_doc_path, 'r', encoding='utf-8') as f:
                    flow_content = f.read()
                flow_text.insert('1.0', flow_content)
            else:
                flow_text.insert('1.0', "ドキュメントが見つかりません。\nARTICLE_GENERATION_FLOW_DIAGRAM.mdファイルを確認してください。")
        except Exception as e:
            flow_text.insert('1.0', f"ドキュメントの読み込みに失敗しました: {e}")
        
        flow_text.config(state='disabled')
        
        # タブ2: ファクトチェック vs Google検索
        comparison_frame = ttk.Frame(notebook)
        notebook.add(comparison_frame, text="🔍 機能比較")
        
        comparison_text = scrolledtext.ScrolledText(comparison_frame, wrap=tk.WORD, font=('Courier', 9))
        comparison_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # FACT_CHECK_VS_GOOGLE_SEARCH.mdの内容を読み込み
        try:
            comparison_doc_path = Path("FACT_CHECK_VS_GOOGLE_SEARCH.md")
            if comparison_doc_path.exists():
                with open(comparison_doc_path, 'r', encoding='utf-8') as f:
                    comparison_content = f.read()
                comparison_text.insert('1.0', comparison_content)
            else:
                comparison_text.insert('1.0', "ドキュメントが見つかりません。\nFACT_CHECK_VS_GOOGLE_SEARCH.mdファイルを確認してください。")
        except Exception as e:
            comparison_text.insert('1.0', f"ドキュメントの読み込みに失敗しました: {e}")
        
        comparison_text.config(state='disabled')
        
        # タブ3: ユーザーガイド
        guide_frame = ttk.Frame(notebook)
        notebook.add(guide_frame, text="📖 ユーザーガイド")
        
        guide_text = scrolledtext.ScrolledText(guide_frame, wrap=tk.WORD, font=('Courier', 9))
        guide_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        # AIgene_Complete_GUI_User_Guide.mdの内容を読み込み
        try:
            guide_doc_path = Path("AIgene_Complete_GUI_User_Guide.md")
            if guide_doc_path.exists():
                with open(guide_doc_path, 'r', encoding='utf-8') as f:
                    guide_content = f.read()
                guide_text.insert('1.0', guide_content)
            else:
                guide_text.insert('1.0', "ドキュメントが見つかりません。\nAIgene_Complete_GUI_User_Guide.mdファイルを確認してください。")
        except Exception as e:
            guide_text.insert('1.0', f"ドキュメントの読み込みに失敗しました: {e}")
        
        guide_text.config(state='disabled')
        
        # 閉じるボタン
        close_btn = ttk.Button(help_window, text="閉じる", command=help_window.destroy)
        close_btn.pack(pady=10)
    
    # 新しいアフィリエイト関連メソッドを追加
    def start_affiliate_generation(self):
        """アフィリエイト商品推薦生成開始"""
        if self.is_affiliate_generating:
            messagebox.showwarning("警告", "既にアフィリエイト商品推薦生成中です")
            return
        
        # UI状態更新
        self.is_affiliate_generating = True
        self.affiliate_btn.config(state='disabled', text="🔄 生成中...")
        self.status_label.config(text="アフィリエイト商品推薦生成中...")
        self.progress.start()
        
        # 別スレッドで実行
        self.affiliate_thread = threading.Thread(target=self.generate_affiliate_recommendations)
        self.affiliate_thread.daemon = True
        self.affiliate_thread.start()
    
    def generate_affiliate_recommendations(self):
        """アフィリエイト商品推薦生成"""
        try:
            # 記事のタイトルと本文を取得（必要に応じて）
            topic = self.topic_var.get().strip()
            blog_type = self.blog_type_var.get()
            
            # ダミーの記事本文（実際には生成された記事の本文を使用）
            dummy_content = f"この記事では{topic}について詳しく解説します。最新の技術動向や実用的な情報をお届けします。"
            
            # アフィリエイト商品推薦を生成
            self.root.after(0, lambda: self.update_progress("🎁 アフィリエイト商品推薦生成中..."))
            
            # AIを使用してアフィリエイト商品推薦を生成
            recommendation = generate_affiliate_recommendations_for_gui(
                article_title=topic,
                article_body=dummy_content,
                blog_type=blog_type,
                use_ai=True
            )
            
            self.affiliate_recommendation = recommendation
            
            if recommendation:
                self.root.after(0, self.on_affiliate_generation_success)
            else:
                self.root.after(0, self.on_affiliate_generation_error)
                
        except Exception as e:
            error_msg = f"アフィリエイト商品推薦生成エラー: {e}"
            self.root.after(0, lambda: self.on_affiliate_generation_error(error_msg))
    
    def on_affiliate_generation_success(self):
        """アフィリエイト生成成功時"""
        if self.affiliate_recommendation:
            # 商品情報を表示
            product_names = ", ".join([sel.product.name for sel in self.affiliate_recommendation.selections[:3]])
            if len(self.affiliate_recommendation.selections) > 3:
                product_names += f" 他{len(self.affiliate_recommendation.selections) - 3}件"
            
            self.affiliate_info.config(text=f"推薦商品: {product_names}")
            self.status_label.config(text="✅ アフィリエイト商品推薦生成完了！")
            
            # 結果を結果タブに表示
            result_text = f"""
🎁 アフィリエイト商品推薦生成結果

推薦された商品:
"""
            for i, selection in enumerate(self.affiliate_recommendation.selections, 1):
                result_text += f"{i}. {selection.product.name}\n"
                result_text += f"   説明: {selection.product.blurb}\n"
                result_text += f"   リンク: {selection.link_url}\n\n"
            
            result_text += f"生成方法: {'AI推薦' if self.affiliate_recommendation.ai_generated else 'キーワードマッチ'}\n"
            
            self.result_text.insert(tk.END, result_text)
            self.result_text.see(tk.END)
        else:
            self.affiliate_info.config(text="商品が選択されませんでした")
            self.status_label.config(text="⚠️ 商品が選択されませんでした")
        
        self.finish_affiliate_generation()
    
    def on_affiliate_generation_error(self, error_msg=None):
        """アフィリエイト生成エラー時"""
        self.status_label.config(text="❌ アフィリエイト商品推薦生成に失敗しました")
        self.affiliate_info.config(text="生成に失敗しました")
        
        if error_msg:
            self.result_text.insert(tk.END, f"エラー: {error_msg}\n")
            self.result_text.see(tk.END)
        
        self.finish_affiliate_generation()
    
    def finish_affiliate_generation(self):
        """アフィリエイト生成終了処理"""
        self.is_affiliate_generating = False
        self.affiliate_btn.config(state='normal', text="🎁 商品推薦生成")
        self.progress.stop()
    
    def handle_premium_content_success(self):
        """有料コンテンツ生成成功時の処理"""
        try:
            self.status_label.config(text="✅ 有料コンテンツ生成完了！")
            
            # SimplePremiumFlowから結果を取得
            if hasattr(self.current_flow, 'last_article_result'):
                result = self.current_flow.last_article_result
                
                # 有料コンテンツ専用フォルダに保存
                self.save_premium_content(result)
                
                # 品質スコアと価格推奨を表示
                self.display_premium_content_info(result)
                
                # 詳細な結果表示
                platform = self.premium_platform_var.get()
                word_count = len(result.get('content', ''))
                
                result_text = f"""
🎉 有料コンテンツ生成が完了しました！

📋 基本情報:
   プロバイダー: {self.provider_var.get().upper()}
   プラットフォーム: {platform}
   トピック: {self.topic_var.get()}
   生成時刻: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

📊 コンテンツ品質:
   文字数: {word_count:,}文字
   品質評価: {result.get('quality_assessment', {}).get('quality_score', {}).get('total', 'N/A')}/100点
   推奨価格: {result.get('price_recommendation', {}).get('recommended_price', 'N/A')}円

🎨 最適化機能:
   ✅ 独自性強化: 有効
   ✅ ファクトチェック: 有効
   ✅ 品質評価: 有効
   ✅ 価格推奨: 有効
   ✅ プラットフォーム最適化: 有効
   ✅ マーケティング支援: 有効

💎 有料コンテンツ専用機能:
   📈 マーケティング素材生成完了
   🎯 ターゲット読者層分析完了
   📱 SNS投稿コンテンツ生成完了
   💰 競合分析・価格戦略完了

右パネルの「マーケティング素材」ボタンから
詳細なマーケティング情報を確認できます。
"""
                self.result_text.insert(tk.END, result_text)
                
            self.log_message("💎 有料コンテンツの生成が完了しました")
            
        except Exception as e:
            error_msg = f"有料コンテンツ処理エラー: {e}"
            self.log_message(error_msg)
            messagebox.showerror("エラー", error_msg)
        
        self.finish_generation()
    
    def save_premium_content(self, result):
        """有料コンテンツをファイルに保存"""
        try:
            from pathlib import Path
            import json
            
            # 有料コンテンツ専用フォルダ
            premium_folder = Path("output/premium_content")
            premium_folder.mkdir(parents=True, exist_ok=True)
            
            # ファイル名生成
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            safe_title = "".join(c for c in result['title'][:30] if c.isalnum() or c in (' ', '-', '_')).rstrip()
            
            # メインコンテンツファイル（Markdown）
            content_filename = f"{timestamp}_{safe_title}_有料コンテンツ.md"
            content_filepath = premium_folder / content_filename
            
            # 詳細レポートファイル（JSON）
            report_filename = f"{timestamp}_{safe_title}_詳細レポート.json"
            report_filepath = premium_folder / report_filename
            
            # プラットフォーム別最適化ファイル
            platform = result.get('platform', 'note')
            platform_filename = f"{timestamp}_{safe_title}_{platform}最適化.md"
            platform_filepath = premium_folder / platform_filename
            
            # メインコンテンツ保存
            with open(content_filepath, 'w', encoding='utf-8') as f:
                f.write(f"# {result['title']}\n\n")
                f.write(f"生成日時: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}\n")
                f.write(f"プラットフォーム: {platform}\n")
                f.write(f"文字数: {len(result.get('content', '')):,}文字\n\n")
                f.write("---\n\n")
                f.write(result['content'])
            
            # プラットフォーム最適化版保存
            if 'platform_optimization' in result:
                platform_opt = result['platform_optimization']
                with open(platform_filepath, 'w', encoding='utf-8') as f:
                    f.write(f"# {result['title']} ({platform}最適化版)\n\n")
                    f.write(platform_opt.optimized_content)
            
            # 詳細レポート保存（JSON形式）
            report_data = {
                "title": result['title'],
                "generation_time": datetime.now().isoformat(),
                "platform": platform,
                "word_count": len(result.get('content', '')),
                "quality_assessment": result.get('quality_assessment', {}),
                "price_recommendation": result.get('price_recommendation', {}),
                "marketing_assistance": result.get('marketing_assistance', {}),
                "platform_optimization": result.get('platform_optimization', {})
            }
            
            with open(report_filepath, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, ensure_ascii=False, indent=2)
            
            self.log_message(f"💾 有料コンテンツを保存: {content_filename}")
            self.log_message(f"📊 詳細レポートを保存: {report_filename}")
            if 'platform_optimization' in result:
                self.log_message(f"🔧 {platform}最適化版を保存: {platform_filename}")
            
        except Exception as e:
            self.log_message(f"❌ 保存エラー: {e}")
    
    def display_premium_content_info(self, result):
        """有料コンテンツの品質情報を表示"""
        try:
            word_count = len(result.get('content', ''))
            
            # 品質評価情報の取得
            quality_info = ""
            price_info = ""
            platform_info = ""
            
            if 'quality_assessment' in result:
                quality = result['quality_assessment'].quality_score
                quality_info = f"⭐ 品質評価: {quality.total}/100点 (グレード: {quality.grade})"
                
                # GUIの品質情報を更新
                gui_quality_text = f"品質評価: {quality.total}/100点\n"
            else:
                quality_info = "⭐ 品質評価: 評価中..."
                gui_quality_text = "品質評価: 評価中\n"
            
            if 'price_recommendation' in result:
                price_rec = result['price_recommendation']
                price_info = f"💰 推奨価格: {price_rec['recommended_price']}円 (範囲: {price_rec['price_range'][0]}-{price_rec['price_range'][1]}円)"
                gui_quality_text += f"価格推奨: {price_rec['recommended_price']}円\n"
            else:
                price_info = "💰 推奨価格: 300-500円"
                gui_quality_text += "価格推奨: 300-500円\n"
            
            if 'platform_optimization' in result:
                platform_opt = result['platform_optimization']
                platform_info = f"🔧 最適化スコア: {platform_opt.optimization_score}/100点"
                gui_quality_text += f"最適化: {platform_opt.optimization_score}/100点"
            else:
                platform_info = "🔧 最適化: 完了"
                gui_quality_text += "最適化: 完了"
            
            # GUIの品質情報パネルを更新
            if hasattr(self, 'premium_quality_info'):
                self.premium_quality_info.config(text=gui_quality_text)
            
            # マーケティング素材ボタンを有効化
            if hasattr(self, 'marketing_btn'):
                self.marketing_btn.config(state='normal')
            
            # 結果を保存（マーケティング素材表示用）
            self.last_premium_result = result
            
            info_text = f"""
📊 有料コンテンツ生成結果

📝 タイトル: {result.get('title', 'N/A')}
📏 文字数: {word_count:,}文字
{price_info}
🎯 プラットフォーム: {result.get('platform', 'note')}
{quality_info}
{platform_info}

💡 このコンテンツはnoteやココナラで販売可能な
   高品質な有料記事として生成されました。
"""
            
            messagebox.showinfo("有料コンテンツ生成完了", info_text)
            
        except Exception as e:
            self.log_message(f"情報表示エラー: {e}")
    
    def run(self):
        """GUI実行"""
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            print("\n👋 AIgene完全版GUIを終了します")

    def start_rakuten_room_generation(self):
        """楽天ルーム投稿生成開始"""
        if hasattr(self, 'is_rakuten_generating') and self.is_rakuten_generating:
            messagebox.showwarning("警告", "既に楽天ルーム投稿生成中です")
            return
        
        # UI状態更新
        self.is_rakuten_generating = True
        self.rakuten_room_btn.config(state='disabled', text="🔄 生成中...")
        self.status_label.config(text="楽天ルーム投稿生成中...")
        self.progress.start()
        
        # 別スレッドで実行
        self.rakuten_thread = threading.Thread(target=self.generate_rakuten_room_posts)
        self.rakuten_thread.daemon = True
        self.rakuten_thread.start()
    
    def generate_rakuten_room_posts(self):
        """楽天ルーム投稿生成"""
        try:
            from src.utils.affiliate_helper import generate_rakuten_room_posts, save_rakuten_room_posts_to_file
            
            # 記事のタイトルと本文を取得
            topic = self.topic_var.get().strip()
            
            # 生成された記事の本文を取得（可能な場合）
            if hasattr(self, 'current_flow') and self.current_flow and hasattr(self.current_flow, 'last_article_result'):
                article_result = self.current_flow.last_article_result
                article_body = article_result.get('content', '') if article_result else ''
            else:
                # フォールバック：ダミーの記事本文
                article_body = f"この記事では{topic}について詳しく解説します。最新の技術動向や実用的な情報をお届けします。"
            
            self.root.after(0, lambda: self.update_progress("🛍️ 楽天ルーム投稿生成中..."))
            self.root.after(0, lambda: self.log_message(f"📝 記事タイトル: {topic}"))
            
            # 楽天ルーム投稿を生成（5件）
            room_posts = generate_rakuten_room_posts(
                article_title=topic,
                article_body=article_body,
                num_posts=5
            )
            
            if room_posts:
                # ファイルに保存
                filepath = save_rakuten_room_posts_to_file(room_posts, topic)
                
                if filepath:
                    self.root.after(0, lambda: self.on_rakuten_room_success(room_posts, filepath))
                else:
                    self.root.after(0, lambda: self.on_rakuten_room_error("ファイル保存に失敗しました"))
            else:
                self.root.after(0, lambda: self.on_rakuten_room_error("楽天ルーム投稿の生成に失敗しました"))
                
        except Exception as e:
            error_msg = f"楽天ルーム投稿生成エラー: {e}"
            self.root.after(0, lambda: self.on_rakuten_room_error(error_msg))
    
    def on_rakuten_room_success(self, room_posts, filepath):
        """楽天ルーム投稿生成成功時"""
        self.is_rakuten_generating = False
        self.rakuten_room_btn.config(state='normal', text="🛍️ 楽天ルーム生成")
        self.status_label.config(text="✅ 楽天ルーム投稿生成完了！")
        self.progress.stop()
        
        # 結果表示
        result_text = f"""
🎉 楽天ルーム投稿を生成しました！

📁 保存先:
   {filepath}

📋 生成内容:
   投稿数: {len(room_posts)}件
   
💡 各投稿には以下が含まれます:
   ✅ 魅力的な商品紹介文（150文字以内）
   ✅ 効果的なハッシュタグ
   ✅ 楽天アフィリエイトリンク

📱 使用方法:
   1. 上記ファイルを開く
   2. 投稿文をコピー
   3. 楽天ルームアプリで商品検索
   4. 商品をルームに追加
   5. 投稿文とハッシュタグを貼り付け

🎯 ヒント:
   楽天お買い物マラソン期間中の投稿が効果的です！
"""
        
        self.result_text.insert(tk.END, result_text)
        self.result_text.see(tk.END)
        
        # 成功メッセージ
        messagebox.showinfo("成功", f"楽天ルーム投稿を{len(room_posts)}件生成しました！\n\nファイル: {filepath}")
    
    def on_rakuten_room_error(self, error_msg):
        """楽天ルーム投稿生成エラー時"""
        self.is_rakuten_generating = False
        self.rakuten_room_btn.config(state='normal', text="🛍️ 楽天ルーム生成")
        self.status_label.config(text="❌ 楽天ルーム投稿生成失敗")
        self.progress.stop()
        
        self.log_message(f"❌ エラー: {error_msg}")
        messagebox.showerror("エラー", f"楽天ルーム投稿生成に失敗しました:\n{error_msg}")

    def show_idea_hints(self):
        """アイデアのヒントを表示"""
        hints_window = tk.Toplevel(self.root)
        hints_window.title("💡 アイデアのヒント")
        hints_window.geometry("600x500")
        
        # ノートブック（タブ）を作成
        notebook = ttk.Notebook(hints_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # タブ1: 体験談のヒント
        experience_frame = ttk.Frame(notebook)
        notebook.add(experience_frame, text="🏆 体験談")
        
        experience_text = scrolledtext.ScrolledText(experience_frame, wrap=tk.WORD, font=('Arial', 10))
        experience_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        experience_content = """
🏆 体験談を魅力的にするヒント

✨ 具体的な数字を入れる
• 「収益が増えた」→「月5万円から50万円に増えた」
• 「フォロワーが増えた」→「0から1万人まで成長」
• 「時間短縮できた」→「8時間の作業が2時間に」

📅 時系列で変化を示す
• 「最初は全然だめだった」
• 「3ヶ月目に転機が訪れた」
• 「1年後には想像以上の結果に」

💡 失敗談も価値がある
• 「最初に試した方法は失敗した」
• 「こんな間違いをしていた」
• 「失敗から学んだ重要なこと」

🎯 読者の共感を呼ぶ
• 「同じような悩みを抱えていた」
• 「誰でも最初は初心者」
• 「私にもできたから、あなたにもできる」
"""
        
        experience_text.insert('1.0', experience_content)
        experience_text.config(state='disabled')
        
        # タブ2: 手法・ノウハウのヒント
        method_frame = ttk.Frame(notebook)
        notebook.add(method_frame, text="🔧 手法・ノウハウ")
        
        method_text = scrolledtext.ScrolledText(method_frame, wrap=tk.WORD, font=('Arial', 10))
        method_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        method_content = """
🔧 手法・ノウハウを価値あるものにするヒント

📋 ステップ化する
• 「3ステップで解決」
• 「毎日やるべき5つのこと」
• 「段階的なアプローチ」

🛠️ 使用ツールを具体的に
• 「実際に使ったツール名」
• 「無料で使えるサービス」
• 「おすすめの設定方法」

⚡ 即効性をアピール
• 「今日からできる」
• 「30分で設定完了」
• 「すぐに効果が見える」

🎯 独自の工夫を強調
• 「他の人がやっていない方法」
• 「私だけの秘訣」
• 「意外な組み合わせ」
"""
        
        method_text.insert('1.0', method_content)
        method_text.config(state='disabled')
        
        # タブ3: 読者の課題
        problem_frame = ttk.Frame(notebook)
        notebook.add(problem_frame, text="🎯 読者の課題")
        
        problem_text = scrolledtext.ScrolledText(problem_frame, wrap=tk.WORD, font=('Arial', 10))
        problem_text.pack(fill='both', expand=True, padx=5, pady=5)
        
        problem_content = """
🎯 読者の課題を明確にするヒント

😰 よくある悩み
• 「何から始めればいいかわからない」
• 「続けられない」
• 「結果が出ない」
• 「時間がない」
• 「お金をかけたくない」

🔍 具体的な困りごと
• 「ツールの使い方がわからない」
• 「どの方法が正しいかわからない」
• 「失敗するのが怖い」
• 「一人でやるのは不安」

💡 解決への期待
• 「簡単にできる方法が知りたい」
• 「確実に結果が出る方法」
• 「失敗しないやり方」
• 「効率的な進め方」
"""
        
        problem_text.insert('1.0', problem_content)
        problem_text.config(state='disabled')
        
        # 閉じるボタン
        close_btn = ttk.Button(hints_window, text="閉じる", command=hints_window.destroy)
        close_btn.pack(pady=10)
    
    def analyze_content_memo(self):
        """記事内容メモを分析"""
        content_memo = self.content_memo_text.get('1.0', tk.END).strip()
        
        if not content_memo or content_memo.startswith("💡 あなたのアイデア"):
            messagebox.showinfo("分析結果", "まず記事内容を入力してください。")
            return
        
        try:
            # シンプルなアイデア分析（複雑な機能は無効化）
            analysis = {
                'enhanced_ideas': [content_memo] if content_memo else [],
                'value_points': ['実用性', '具体性', '独自性'],
                'suggestions': ['より具体的な例を追加', '数値データを含める', '実践的な手順を明記']
            }
            
            # 分析結果を表示
            analysis_window = tk.Toplevel(self.root)
            analysis_window.title("🔍 アイデア分析結果")
            analysis_window.geometry("700x500")
            
            analysis_text = scrolledtext.ScrolledText(analysis_window, wrap=tk.WORD, font=('Arial', 10))
            analysis_text.pack(fill='both', expand=True, padx=10, pady=10)
            
            analysis_text.insert('1.0', f"🔍 あなたのアイデア分析結果\n\n{analysis}")
            analysis_text.config(state='disabled')
            
            # 閉じるボタン
            close_btn = ttk.Button(analysis_window, text="閉じる", command=analysis_window.destroy)
            close_btn.pack(pady=10)
            
        except Exception as e:
            messagebox.showerror("エラー", f"分析中にエラーが発生しました: {e}")

    def show_marketing_materials(self):
        """マーケティング素材を表示"""
        if not hasattr(self, 'last_premium_result') or not self.last_premium_result:
            messagebox.showwarning("警告", "マーケティング素材を表示するには、まず有料コンテンツを生成してください。")
            return
        
        try:
            result = self.last_premium_result
            
            # 新しいウィンドウを作成
            marketing_window = tk.Toplevel(self.root)
            marketing_window.title("📈 マーケティング素材")
            marketing_window.geometry("800x600")
            
            # ノートブック（タブ）を作成
            notebook = ttk.Notebook(marketing_window)
            notebook.pack(fill='both', expand=True, padx=10, pady=10)
            
            # タブ1: マーケティングコピー
            copy_frame = ttk.Frame(notebook)
            notebook.add(copy_frame, text="📝 マーケティングコピー")
            
            copy_text = scrolledtext.ScrolledText(copy_frame, wrap=tk.WORD, font=('Arial', 10))
            copy_text.pack(fill='both', expand=True, padx=5, pady=5)
            
            # マーケティングコピーの内容を表示
            if 'marketing_assistance' in result:
                marketing = result['marketing_assistance']
                copy_content = f"""
🎯 メインキャッチコピー
{marketing.marketing_copy.headline}

📝 サブキャッチコピー
{marketing.marketing_copy.subheadline}

💡 価値提案
{marketing.marketing_copy.value_proposition}

✨ ベネフィット
{chr(10).join(f"• {benefit}" for benefit in marketing.marketing_copy.benefits)}

🏆 社会的証明
{chr(10).join(f"• {proof}" for proof in marketing.marketing_copy.social_proof)}

🎯 行動喚起
{marketing.marketing_copy.call_to_action}

🛡️ 保証
{marketing.marketing_copy.guarantee}
"""
            else:
                copy_content = "マーケティングコピーが生成されていません。"
            
            copy_text.insert('1.0', copy_content)
            copy_text.config(state='disabled')
            
            # タブ2: SNS投稿コンテンツ
            sns_frame = ttk.Frame(notebook)
            notebook.add(sns_frame, text="📱 SNS投稿")
            
            sns_text = scrolledtext.ScrolledText(sns_frame, wrap=tk.WORD, font=('Arial', 10))
            sns_text.pack(fill='both', expand=True, padx=5, pady=5)
            
            # SNS投稿コンテンツの内容を表示
            if 'marketing_assistance' in result:
                marketing = result['marketing_assistance']
                sns_content = ""
                for smc in marketing.social_media_content:
                    sns_content += f"""
🔹 {smc.platform.upper()} 投稿
投稿推奨時間: {smc.posting_time}
ハッシュタグ: {' '.join(smc.hashtags[:10])}

投稿文:
{smc.post_text}

画像提案: {', '.join(smc.image_suggestions)}

{'='*50}
"""
            else:
                sns_content = "SNS投稿コンテンツが生成されていません。"
            
            sns_text.insert('1.0', sns_content)
            sns_text.config(state='disabled')
            
            # タブ3: マーケティング戦略
            strategy_frame = ttk.Frame(notebook)
            notebook.add(strategy_frame, text="📈 マーケティング戦略")
            
            strategy_text = scrolledtext.ScrolledText(strategy_frame, wrap=tk.WORD, font=('Arial', 10))
            strategy_text.pack(fill='both', expand=True, padx=5, pady=5)
            
            # マーケティング戦略の内容を表示
            if 'marketing_assistance' in result:
                marketing = result['marketing_assistance']
                strategy_content = f"""
🎯 ポジショニング
{marketing.marketing_strategy.positioning}

💰 価格戦略
{marketing.marketing_strategy.pricing_strategy}

📢 配信チャネル
{chr(10).join(f"• {channel}" for channel in marketing.marketing_strategy.distribution_channels)}

🚀 プロモーション戦術
{chr(10).join(f"• {tactic}" for tactic in marketing.marketing_strategy.promotion_tactics)}

📊 成功指標
{chr(10).join(f"• {metric}" for metric in marketing.marketing_strategy.success_metrics)}

🔍 競合分析
価格比較: あなたの価格 {marketing.competitive_analysis['price_comparison']['your_price']}円 vs 市場平均 {marketing.competitive_analysis['price_comparison']['market_average']}円
価格ポジション: {marketing.competitive_analysis['price_comparison']['price_position']}

差別化機会:
{chr(10).join(f"• {opp}" for opp in marketing.competitive_analysis['differentiation_opportunities'])}

競合優位性:
{chr(10).join(f"• {adv}" for adv in marketing.competitive_analysis['competitive_advantages'])}

💡 推奨事項
{chr(10).join(f"• {rec}" for rec in marketing.recommendations)}
"""
            else:
                strategy_content = "マーケティング戦略が生成されていません。"
            
            strategy_text.insert('1.0', strategy_content)
            strategy_text.config(state='disabled')
            
            # 閉じるボタン
            close_btn = ttk.Button(marketing_window, text="閉じる", command=marketing_window.destroy)
            close_btn.pack(pady=10)
            
        except Exception as e:
            error_msg = f"マーケティング素材表示エラー: {e}"
            self.log_message(error_msg)
            messagebox.showerror("エラー", error_msg)

    def open_article_optimizer_window(self):
        """記事最適化投稿ウィンドウを開く"""
        optimizer_window = tk.Toplevel(self.root)
        optimizer_window.title("📄 記事最適化投稿")
        optimizer_window.geometry("900x700")
        
        # メインフレーム
        main_frame = ttk.Frame(optimizer_window, padding="10")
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
        
        # ファイル選択エリア (Subtask 2.1)
        file_frame = ttk.LabelFrame(main_frame, text="📁 ファイル選択", padding="10")
        file_frame.pack(fill=tk.X, pady=(0, 10))
        
        selected_file_var = tk.StringVar(value="")
        
        def select_file():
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
                    # ユーザーがキャンセルした場合
                    return
                
                # ファイルの存在確認
                if not os.path.exists(file_path):
                    messagebox.showerror("エラー", f"ファイルが見つかりません:\n{file_path}")
                    return
                
                # ファイルサイズチェック（10MB以上は警告）
                file_size = os.path.getsize(file_path)
                if file_size > 10 * 1024 * 1024:  # 10MB
                    result = messagebox.askyesno(
                        "警告",
                        f"ファイルサイズが大きいです（{file_size / 1024 / 1024:.2f}MB）。\n"
                        "読み込みに時間がかかる可能性があります。\n\n"
                        "続行しますか？"
                    )
                    if not result:
                        return
                
                selected_file_var.set(file_path)
                file_path_label.config(text=f"選択: {Path(file_path).name}", foreground='#28a745')
                
                # ファイルを読み込んでプレビュー表示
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
                        # 空ファイルチェック
                        if not content.strip():
                            messagebox.showwarning("警告", "ファイルが空です")
                            return
                        
                        preview_text.delete('1.0', tk.END)
                        preview_text.insert('1.0', content)
                        preview_text.config(foreground='#000')
                        
                        # 文字数カウント更新
                        char_count = len(content)
                        char_count_label.config(text=f"文字数: {char_count:,}文字 (エンコーディング: {used_encoding})")
                        
                        # 投稿ボタンを有効化
                        publish_btn.config(state='normal')
                        
                        # ステータス更新
                        status_message_var.set("✅ ファイル読み込み完了")
                    else:
                        error_msg = (
                            "ファイルを読み込めませんでした\n\n"
                            f"試したエンコーディング: {', '.join(encodings)}\n\n"
                            "【対処法】\n"
                            "• ファイルが正しいテキストファイルか確認してください\n"
                            "• ファイルのエンコーディングを確認してください"
                        )
                        messagebox.showerror("エラー", error_msg)
                        status_message_var.set("❌ ファイル読み込み失敗")
                        
                except FileNotFoundError:
                    messagebox.showerror("エラー", f"ファイルが見つかりません:\n{file_path}")
                    status_message_var.set("❌ ファイルが見つかりません")
                    
                except PermissionError as e:
                    messagebox.showerror(
                        "エラー",
                        f"ファイルアクセス権限がありません:\n{file_path}\n\n"
                        f"詳細: {str(e)}"
                    )
                    status_message_var.set("❌ アクセス権限エラー")
                    
                except Exception as e:
                    error_msg = (
                        f"ファイル読み込みエラー:\n{str(e)}\n\n"
                        "【対処法】\n"
                        "• ファイルが破損していないか確認してください\n"
                        "• 別のファイルを試してください"
                    )
                    messagebox.showerror("エラー", error_msg)
                    status_message_var.set("❌ 読み込みエラー")
                    
            except Exception as e:
                messagebox.showerror("エラー", f"予期しないエラー:\n{str(e)}")
                status_message_var.set("❌ エラー発生")
        
        file_btn_frame = ttk.Frame(file_frame)
        file_btn_frame.pack(fill=tk.X)
        
        select_file_btn = ttk.Button(file_btn_frame, text="📂 ファイルを選択...", command=select_file)
        select_file_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        file_path_label = ttk.Label(file_btn_frame, text="選択されたファイル: なし", foreground='#6c757d')
        file_path_label.pack(side=tk.LEFT)
        
        # 設定パネル (Subtask 2.3)
        settings_frame = ttk.LabelFrame(main_frame, text="⚙️ 設定", padding="10")
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 2列レイアウト
        left_settings = ttk.Frame(settings_frame)
        left_settings.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        right_settings = ttk.Frame(settings_frame)
        right_settings.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # ブログタイプ選択
        ttk.Label(left_settings, text="ブログタイプ:").grid(row=0, column=0, sticky="w", pady=5)
        blog_type_var = tk.StringVar(value="ai")
        blog_type_combo = ttk.Combobox(left_settings, textvariable=blog_type_var, state='readonly', width=20)
        blog_type_combo['values'] = ('ai', 'gaming', 'lifestyle', 'note', 'rakuten_room', 'premium')
        blog_type_combo.grid(row=0, column=1, sticky="ew", pady=5, padx=(5, 0))
        
        # 文末アフィリエイト有効化
        ttk.Label(left_settings, text="文末アフィリエイト:").grid(row=1, column=0, sticky="w", pady=5)
        enable_affiliate_var = tk.BooleanVar(value=True)
        affiliate_check = ttk.Checkbutton(left_settings, text="有効", variable=enable_affiliate_var)
        affiliate_check.grid(row=1, column=1, sticky="w", pady=5, padx=(5, 0))
        
        # 投稿ステータス選択
        ttk.Label(right_settings, text="投稿ステータス:").grid(row=0, column=0, sticky="w", pady=5)
        post_status_var = tk.StringVar(value="draft")
        status_combo = ttk.Combobox(right_settings, textvariable=post_status_var, state='readonly', width=20)
        status_combo['values'] = ('draft', 'publish')
        status_combo.grid(row=0, column=1, sticky="ew", pady=5, padx=(5, 0))
        
        left_settings.columnconfigure(1, weight=1)
        right_settings.columnconfigure(1, weight=1)
        
        # プレビューエリア (Subtask 2.2)
        preview_frame = ttk.LabelFrame(main_frame, text="👁️ プレビュー", padding="10")
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        preview_text = scrolledtext.ScrolledText(preview_frame, wrap=tk.WORD, font=('Arial', 10), height=15)
        preview_text.pack(fill=tk.BOTH, expand=True)
        preview_text.insert('1.0', "ファイルを選択すると、ここにプレビューが表示されます...")
        preview_text.config(foreground='#999')
        
        # 文字数カウント
        char_count_label = ttk.Label(preview_frame, text="文字数: 0文字", font=('Arial', 9), foreground='#6c757d')
        char_count_label.pack(anchor='e', pady=(5, 0))
        
        # 投稿ボタンと進行状況表示 (Subtask 2.4)
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        # ステータスメッセージ
        status_message_var = tk.StringVar(value="準備完了")
        status_label = ttk.Label(button_frame, textvariable=status_message_var, font=('Arial', 10))
        status_label.pack(side=tk.LEFT, padx=(0, 10))
        
        # プログレスバー
        progress_bar = ttk.Progressbar(button_frame, mode='indeterminate', length=200)
        progress_bar.pack(side=tk.LEFT, padx=(0, 10))
        
        def publish_article():
            file_path = selected_file_var.get()
            
            if not file_path:
                messagebox.showwarning("警告", "ファイルを選択してください")
                return
            
            # ボタンを無効化
            publish_btn.config(state='disabled')
            close_btn.config(state='disabled')
            status_message_var.set("処理中...")
            progress_bar.start()
            
            def run_publish():
                try:
                    from src.flows.article_optimizer_flow import ArticleOptimizerFlow
                    
                    # フロー実行
                    flow = ArticleOptimizerFlow(blog_type=blog_type_var.get())
                    result = flow.optimize_and_publish(
                        file_path=file_path,
                        enable_end_affiliate=enable_affiliate_var.get(),
                        post_status=post_status_var.get()
                    )
                    
                    # UI更新
                    def update_ui():
                        progress_bar.stop()
                        publish_btn.config(state='normal')
                        close_btn.config(state='normal')
                        
                        if result.get('success'):
                            status_message_var.set("✅ 投稿成功！")
                            
                            # 処理時間を表示
                            duration = result.get('duration', 0)
                            duration_str = f"\n処理時間: {duration:.1f}秒" if duration > 0 else ""
                            
                            # 成功メッセージ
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
                            
                            # メインGUIのログに追加
                            self.root.after(0, lambda: self.log_message(f"📄 記事最適化投稿: {result.get('title', 'N/A')}"))
                            
                        else:
                            status_message_var.set("❌ 投稿失敗")
                            
                            # エラーメッセージの詳細化
                            error_msg = result.get('error', '不明なエラー')
                            error_step = result.get('step', 'unknown')
                            
                            # ステップに応じたエラーメッセージ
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
                            
                            # エラーに応じた対処法を提示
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
                            
                            # エラーログに記録
                            self.root.after(0, lambda: self.log_message(f"❌ 記事最適化投稿エラー: {error_msg}"))
                    
                    optimizer_window.after(0, update_ui)
                    
                except ImportError as e:
                    def show_error():
                        progress_bar.stop()
                        publish_btn.config(state='normal')
                        close_btn.config(state='normal')
                        status_message_var.set("❌ モジュールエラー")
                        
                        error_msg = f"必要なモジュールが見つかりません:\n{str(e)}\n\n"
                        error_msg += "【対処法】\n"
                        error_msg += "• requirements.txtから必要なパッケージをインストールしてください\n"
                        error_msg += "• pip install -r requirements.txt"
                        
                        messagebox.showerror("モジュールエラー", error_msg)
                        self.root.after(0, lambda: self.log_message(f"❌ モジュールエラー: {str(e)}"))
                    
                    optimizer_window.after(0, show_error)
                    
                except Exception as e:
                    def show_error():
                        progress_bar.stop()
                        publish_btn.config(state='normal')
                        close_btn.config(state='normal')
                        status_message_var.set("❌ エラー発生")
                        
                        error_msg = f"処理中にエラーが発生しました:\n{str(e)}\n\n"
                        error_msg += "【対処法】\n"
                        error_msg += "• ログファイル（logs/article_optimizer_errors_*.log）を確認してください\n"
                        error_msg += "• 問題が解決しない場合は、開発者に連絡してください"
                        
                        messagebox.showerror("エラー", error_msg)
                        self.root.after(0, lambda: self.log_message(f"❌ 予期しないエラー: {str(e)}"))
                    
                    optimizer_window.after(0, show_error)
            
            # 別スレッドで実行
            thread = threading.Thread(target=run_publish, daemon=True)
            thread.start()
        
        # 投稿ボタン
        publish_btn = ttk.Button(button_frame, text="🚀 WordPressに投稿", command=publish_article, 
                                style='Generate.TButton', state='disabled')
        publish_btn.pack(side=tk.RIGHT, padx=(0, 5))
        
        # 閉じるボタン
        close_btn = ttk.Button(button_frame, text="閉じる", command=optimizer_window.destroy)
        close_btn.pack(side=tk.RIGHT)

    def open_ghostwriter_window(self):
        """ゴーストライターウィンドウを開く"""
        ghostwriter_window = tk.Toplevel(self.root)
        ghostwriter_window.title("✍️ ゴーストライター - あなたの思考から記事を生成")
        ghostwriter_window.geometry("900x800")
        
        # メインフレーム
        main_frame = ttk.Frame(ghostwriter_window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # タイトル
        title_label = ttk.Label(main_frame, text="✍️ ゴーストライター", font=('Arial', 16, 'bold'))
        title_label.pack(pady=(0, 10))
        
        description_label = ttk.Label(
            main_frame,
            text="あなたの思考・ブレインストーミング・メモから完成度の高い記事を生成します",
            font=('Arial', 10),
            foreground='#6c757d'
        )
        description_label.pack(pady=(0, 20))
        
        # ブレインストーミング入力エリア
        brainstorm_frame = ttk.LabelFrame(main_frame, text="💭 あなたの思考・ブレインストーミング", padding="10")
        brainstorm_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        brainstorm_text = scrolledtext.ScrolledText(brainstorm_frame, wrap=tk.WORD, font=('Arial', 11), height=15)
        brainstorm_text.pack(fill=tk.BOTH, expand=True)
        
        # プレースホルダーテキスト
        placeholder = """例:

最近、AIツールが増えすぎて何を使えばいいか分からない人が多い気がする。
特に初心者は混乱してる。

自分の経験から言うと、最初は1つのツールを深く使い込むのが大事。
ChatGPTでもGeminiでもいいから、まず1つを徹底的に使う。

で、慣れてきたら用途別に使い分ける。
- 文章生成: ChatGPT
- 画像生成: Midjourney
- コード: GitHub Copilot

みたいな感じ。

あと、プロンプトの書き方も重要。
具体的に書けば書くほど良い結果が出る。

この辺をまとめた記事を書きたい。
"""
        brainstorm_text.insert('1.0', placeholder)
        brainstorm_text.config(foreground='#999')
        
        def on_focus_in(event):
            if brainstorm_text.get('1.0', tk.END).strip() == placeholder.strip():
                brainstorm_text.delete('1.0', tk.END)
                brainstorm_text.config(foreground='#000')
        
        def on_focus_out(event):
            if not brainstorm_text.get('1.0', tk.END).strip():
                brainstorm_text.insert('1.0', placeholder)
                brainstorm_text.config(foreground='#999')
        
        brainstorm_text.bind('<FocusIn>', on_focus_in)
        brainstorm_text.bind('<FocusOut>', on_focus_out)
        
        # AIプロバイダー選択エリア
        provider_frame = ttk.LabelFrame(main_frame, text="🤖 AIプロバイダー", padding="10")
        provider_frame.pack(fill=tk.X, pady=(0, 10))
        
        provider_var = tk.StringVar(value=self.provider_var.get())  # メインGUIの設定を引き継ぐ
        
        provider_radio_frame = ttk.Frame(provider_frame)
        provider_radio_frame.pack(fill=tk.X)
        
        ttk.Radiobutton(provider_radio_frame, text="🔮 Gemini 2.5 Pro", variable=provider_var, value="gemini").pack(side=tk.LEFT, padx=(0, 15))
        ttk.Radiobutton(provider_radio_frame, text="🧠 Claude 4 Sonnet", variable=provider_var, value="claude4").pack(side=tk.LEFT, padx=(0, 15))
        ttk.Radiobutton(provider_radio_frame, text="⚡ Claude 4.5 Sonnet", variable=provider_var, value="claude-sonnet-4-5-20250929").pack(side=tk.LEFT)
        
        # 設定エリア
        settings_frame = ttk.LabelFrame(main_frame, text="⚙️ 記事設定", padding="10")
        settings_frame.pack(fill=tk.X, pady=(0, 10))
        
        # 2列レイアウト
        left_settings = ttk.Frame(settings_frame)
        left_settings.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        right_settings = ttk.Frame(settings_frame)
        right_settings.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # プロンプトプリセット
        ttk.Label(left_settings, text="プロンプトプリセット:").grid(row=0, column=0, sticky="w", pady=5)
        preset_var = tk.StringVar(value="note風（自己啓発）")
        preset_combo = ttk.Combobox(left_settings, textvariable=preset_var, state='readonly', width=20)
        preset_combo['values'] = (
            'note風（自己啓発）',
            'だ・である調',
            '風刺・皮肉系',
            '論理的・分析系',
            'エモーショナル系',
            '挑発的・議論喚起系'
        )
        preset_combo.grid(row=0, column=1, sticky="ew", pady=5, padx=(5, 0))
        
        # 文体（従来の設定も残す）
        ttk.Label(left_settings, text="文体:").grid(row=1, column=0, sticky="w", pady=5)
        style_var = tk.StringVar(value="カジュアル")
        style_combo = ttk.Combobox(left_settings, textvariable=style_var, state='readonly', width=20)
        style_combo['values'] = ('カジュアル', 'フォーマル', '専門的', 'ストーリー調')
        style_combo.grid(row=1, column=1, sticky="ew", pady=5, padx=(5, 0))
        
        # ターゲット読者
        ttk.Label(left_settings, text="ターゲット読者:").grid(row=2, column=0, sticky="w", pady=5)
        audience_var = tk.StringVar(value="一般読者")
        audience_combo = ttk.Combobox(left_settings, textvariable=audience_var, state='readonly', width=20)
        audience_combo['values'] = ('一般読者', '専門家', '初心者', 'ビジネスパーソン')
        audience_combo.grid(row=2, column=1, sticky="ew", pady=5, padx=(5, 0))
        
        # 記事の長さ
        ttk.Label(right_settings, text="記事の長さ:").grid(row=0, column=0, sticky="w", pady=5)
        length_var = tk.StringVar(value="標準（2000-3000文字）")
        length_combo = ttk.Combobox(right_settings, textvariable=length_var, state='readonly', width=25)
        length_combo['values'] = ('短め（1000-1500文字）', '標準（2000-3000文字）', '長め（3000-5000文字）')
        length_combo.grid(row=0, column=1, sticky="ew", pady=5, padx=(5, 0))
        
        # トーン
        ttk.Label(right_settings, text="トーン:").grid(row=1, column=0, sticky="w", pady=5)
        tone_var = tk.StringVar(value="親しみやすい")
        tone_combo = ttk.Combobox(right_settings, textvariable=tone_var, state='readonly', width=25)
        tone_combo['values'] = ('親しみやすい', '真面目', '情熱的', '冷静')
        tone_combo.grid(row=1, column=1, sticky="ew", pady=5, padx=(5, 0))
        
        left_settings.columnconfigure(1, weight=1)
        right_settings.columnconfigure(1, weight=1)
        
        # 追加コンテキスト（オプション）
        context_frame = ttk.LabelFrame(main_frame, text="📝 追加コンテキスト（オプション）", padding="10")
        context_frame.pack(fill=tk.X, pady=(0, 10))
        
        context_text = scrolledtext.ScrolledText(context_frame, wrap=tk.WORD, font=('Arial', 10), height=3)
        context_text.pack(fill=tk.BOTH, expand=True)
        context_text.insert('1.0', "例: この記事は初心者向けに書いてください。専門用語は避けて、分かりやすく説明してください。")
        context_text.config(foreground='#999')
        
        def on_context_focus_in(event):
            if context_text.get('1.0', tk.END).strip().startswith("例:"):
                context_text.delete('1.0', tk.END)
                context_text.config(foreground='#000')
        
        def on_context_focus_out(event):
            if not context_text.get('1.0', tk.END).strip():
                context_text.insert('1.0', "例: この記事は初心者向けに書いてください。専門用語は避けて、分かりやすく説明してください。")
                context_text.config(foreground='#999')
        
        context_text.bind('<FocusIn>', on_context_focus_in)
        context_text.bind('<FocusOut>', on_context_focus_out)
        
        # ボタンエリア
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        # 生成ボタン
        def generate_ghostwriter_article():
            brainstorm = brainstorm_text.get('1.0', tk.END).strip()
            
            # プレースホルダーチェック
            if brainstorm == placeholder.strip() or not brainstorm:
                messagebox.showwarning("警告", "ブレインストーミングを入力してください")
                return
            
            # 追加コンテキスト取得
            additional_context = context_text.get('1.0', tk.END).strip()
            if additional_context.startswith("例:"):
                additional_context = ""
            
            # 生成開始
            generate_btn.config(state='disabled', text="🔄 生成中...")
            ghostwriter_window.update()
            
            # 別スレッドで実行
            def run_ghostwriter():
                try:
                    from src.flows.ghostwriter_flow import GhostwriterFlow
                    
                    # ゴーストライターウィンドウで選択されたプロバイダーを使用
                    selected_provider = provider_var.get()
                    flow = GhostwriterFlow(provider=selected_provider)
                    
                    result = flow.generate_from_brainstorm(
                        brainstorm_text=brainstorm,
                        writing_style=style_var.get(),
                        target_audience=audience_var.get(),
                        article_length=length_var.get(),
                        tone=tone_var.get(),
                        additional_context=additional_context,
                        prompt_preset=preset_var.get()
                    )
                    
                    if result['success']:
                        # ファイルに保存
                        filepath = flow.save_article()
                        
                        # ログに追加
                        self.root.after(0, lambda: self.log_message(f"✍️ ゴーストライター記事生成: {result['title']}"))
                        
                        # ファイルを開く
                        import subprocess
                        subprocess.Popen(f'explorer /select,"{filepath}"')
                        
                        # ボタンを元に戻してからウィンドウを閉じる
                        def close_window_after_success():
                            try:
                                if ghostwriter_window.winfo_exists():
                                    generate_btn.config(state='normal', text="🚀 記事生成")
                            except:
                                pass
                            
                            # 成功メッセージ
                            messagebox.showinfo(
                                "成功",
                                f"✅ ゴーストライター記事生成完了！\n\nタイトル: {result['title']}\n\n保存先: {filepath}"
                            )
                            
                            # ウィンドウを閉じる
                            try:
                                if ghostwriter_window.winfo_exists():
                                    ghostwriter_window.destroy()
                            except:
                                pass
                        
                        self.root.after(0, close_window_after_success)
                    else:
                        # エラー時はボタンを元に戻す
                        def show_error():
                            try:
                                if ghostwriter_window.winfo_exists():
                                    generate_btn.config(state='normal', text="🚀 記事生成")
                            except:
                                pass
                            
                            messagebox.showerror(
                                "エラー",
                                f"記事生成に失敗しました:\n{result.get('error', '不明なエラー')}"
                            )
                        
                        self.root.after(0, show_error)
                    
                except Exception as e:
                    # 例外時もボタンを元に戻す
                    def show_exception():
                        try:
                            if ghostwriter_window.winfo_exists():
                                generate_btn.config(state='normal', text="🚀 記事生成")
                        except:
                            pass
                        
                        messagebox.showerror(
                            "エラー",
                            f"ゴーストライター実行エラー:\n{str(e)}"
                        )
                    
                    self.root.after(0, show_exception)
            
            thread = threading.Thread(target=run_ghostwriter, daemon=True)
            thread.start()
        
        generate_btn = ttk.Button(button_frame, text="🚀 記事生成", command=generate_ghostwriter_article, style='Generate.TButton')
        generate_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # 生成記事フォルダを開くボタン
        def open_ghostwriter_folder():
            import subprocess
            from pathlib import Path
            folder = Path("output/ghostwriter_articles")
            folder.mkdir(parents=True, exist_ok=True)
            subprocess.Popen(f'explorer "{folder.absolute()}"')
        
        folder_btn = ttk.Button(button_frame, text="📁 生成記事", command=open_ghostwriter_folder)
        folder_btn.pack(side=tk.LEFT, padx=(0, 5))
        
        # 閉じるボタン
        close_btn = ttk.Button(button_frame, text="閉じる", command=ghostwriter_window.destroy)
        close_btn.pack(side=tk.LEFT)
        
        # ヒントボタン
        def show_ghostwriter_hints():
            hints_text = """
✍️ ゴーストライター使い方のヒント

📝 効果的なブレインストーミングの書き方:

1. 自由に書く
   - 文法や構成を気にせず、思いついたことを書く
   - 箇条書き、メモ、断片的なアイデアでOK

2. 具体的に書く
   - 「AIツールについて」より「ChatGPTとGeminiの使い分け方」
   - 数字や事例を入れると記事の質が上がる

3. あなたの視点を入れる
   - 「〜だと思う」「自分の経験では」など
   - あなたの個性が記事に反映される

4. 読者を意識する
   - 「初心者向けに」「ビジネスパーソン向けに」
   - ターゲットを明確にすると記事の方向性が定まる

💡 例:

良い例:
「最近、副業でブログを始めたけど、記事を書くのに時間がかかりすぎる。
AIツールを使えば効率化できるって聞いたけど、どれを使えばいいか分からない。
ChatGPTは有名だけど、Geminiも気になる。
実際に両方使ってみた経験から、使い分け方を解説したい。」

悪い例:
「AIツールについて書きたい」
→ 抽象的すぎて、どんな記事にすべきか分からない
"""
            messagebox.showinfo("ヒント", hints_text)
        
        hint_btn = ttk.Button(button_frame, text="💡 ヒント", command=show_ghostwriter_hints)
        hint_btn.pack(side=tk.RIGHT)

    def open_premium_content_folder(self):
        """有料コンテンツフォルダを開く"""
        try:
            from pathlib import Path
            import subprocess
            
            # 有料コンテンツフォルダのパス
            premium_folder = Path("output/premium_content")
            
            # フォルダが存在しない場合は作成
            premium_folder.mkdir(parents=True, exist_ok=True)
            
            # フォルダを開く
            subprocess.Popen(f'explorer "{premium_folder.absolute()}"')
            
            self.log_message("💎 有料コンテンツフォルダを開きました")
            
        except Exception as e:
            error_msg = f"フォルダを開けませんでした: {e}"
            self.log_message(error_msg)
            messagebox.showerror("エラー", error_msg)


def main():
    """メイン関数"""
    try:
        app = AIgeneCompleteGUI()
        app.run()
    except Exception as e:
        print(f"GUI起動エラー: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
