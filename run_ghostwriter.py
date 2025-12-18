#!/usr/bin/env python3
"""
ゴーストライター記事生成スクリプト

あなたの思考・ブレインストーミングから記事を生成

使用方法:
    # 対話形式
    python run_ghostwriter.py
    
    # ファイルから読み込み
    python run_ghostwriter.py --brainstorm brainstorm.txt
    
    # 設定を指定
    python run_ghostwriter.py --style フォーマル --audience ビジネスパーソン
"""

import os
import sys
import logging
import argparse
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.flows.ghostwriter_flow import GhostwriterFlow
from dotenv import load_dotenv

# 環境変数を読み込み
load_dotenv()

# ロガー設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


def interactive_mode():
    """対話形式でゴーストライター記事を生成"""
    print("=" * 60)
    print("✍️  ゴーストライター - あなたの思考から記事を生成")
    print("=" * 60)
    print()
    
    # ブレインストーミング入力
    print("📝 あなたの思考・ブレインストーミングを入力してください")
    print("   （複数行入力可能。終了するには空行で Ctrl+D または Ctrl+Z を押してください）")
    print()
    
    lines = []
    try:
        while True:
            line = input()
            lines.append(line)
    except EOFError:
        pass
    
    brainstorm_text = '\n'.join(lines).strip()
    
    if not brainstorm_text:
        print("❌ ブレインストーミングが入力されていません")
        return
    
    print()
    print("⚙️  記事設定")
    print()
    
    # 文体
    print("文体を選択してください:")
    print("  1. カジュアル（デフォルト）")
    print("  2. フォーマル")
    print("  3. 専門的")
    print("  4. ストーリー調")
    style_choice = input("選択 (1-4, Enter=1): ").strip() or "1"
    style_map = {
        "1": "カジュアル",
        "2": "フォーマル",
        "3": "専門的",
        "4": "ストーリー調"
    }
    writing_style = style_map.get(style_choice, "カジュアル")
    
    # ターゲット読者
    print("\nターゲット読者を選択してください:")
    print("  1. 一般読者（デフォルト）")
    print("  2. 専門家")
    print("  3. 初心者")
    print("  4. ビジネスパーソン")
    audience_choice = input("選択 (1-4, Enter=1): ").strip() or "1"
    audience_map = {
        "1": "一般読者",
        "2": "専門家",
        "3": "初心者",
        "4": "ビジネスパーソン"
    }
    target_audience = audience_map.get(audience_choice, "一般読者")
    
    # 記事の長さ
    print("\n記事の長さを選択してください:")
    print("  1. 短め（1000-1500文字）")
    print("  2. 標準（2000-3000文字）（デフォルト）")
    print("  3. 長め（3000-5000文字）")
    length_choice = input("選択 (1-3, Enter=2): ").strip() or "2"
    length_map = {
        "1": "短め（1000-1500文字）",
        "2": "標準（2000-3000文字）",
        "3": "長め（3000-5000文字）"
    }
    article_length = length_map.get(length_choice, "標準（2000-3000文字）")
    
    # トーン
    print("\nトーンを選択してください:")
    print("  1. 親しみやすい（デフォルト）")
    print("  2. 真面目")
    print("  3. 情熱的")
    print("  4. 冷静")
    tone_choice = input("選択 (1-4, Enter=1): ").strip() or "1"
    tone_map = {
        "1": "親しみやすい",
        "2": "真面目",
        "3": "情熱的",
        "4": "冷静"
    }
    tone = tone_map.get(tone_choice, "親しみやすい")
    
    # AIプロバイダー
    print("\nAIプロバイダーを選択してください:")
    print("  1. Gemini（デフォルト）")
    print("  2. Claude 4")
    provider_choice = input("選択 (1-2, Enter=1): ").strip() or "1"
    provider = "gemini" if provider_choice == "1" else "claude4"
    
    print()
    print("🚀 記事生成を開始します...")
    print()
    
    # ゴーストライター実行
    flow = GhostwriterFlow(provider=provider)
    result = flow.generate_from_brainstorm(
        brainstorm_text=brainstorm_text,
        writing_style=writing_style,
        target_audience=target_audience,
        article_length=article_length,
        tone=tone
    )
    
    if result['success']:
        print("✅ 記事生成成功！")
        print()
        print(f"📄 タイトル: {result['title']}")
        print()
        print("=" * 60)
        print(result['content'])
        print("=" * 60)
        print()
        
        # ファイルに保存
        filepath = flow.save_article()
        print(f"💾 記事を保存しました: {filepath}")
        
        # ファイルを開くか確認
        open_file = input("\nファイルを開きますか？ (y/n): ").strip().lower()
        if open_file in ['y', 'yes']:
            import subprocess
            subprocess.Popen(f'explorer /select,"{filepath}"')
    else:
        print(f"❌ 記事生成失敗: {result.get('error', '不明なエラー')}")


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(description='ゴーストライター記事生成')
    parser.add_argument('--brainstorm', type=str, help='ブレインストーミングテキスト（またはファイルパス）')
    parser.add_argument('--provider', choices=['gemini', 'claude4'], default='gemini', help='AIプロバイダー')
    parser.add_argument('--style', default='カジュアル', help='文体（カジュアル/フォーマル/専門的/ストーリー調）')
    parser.add_argument('--audience', default='一般読者', help='ターゲット読者（一般読者/専門家/初心者/ビジネスパーソン）')
    parser.add_argument('--length', default='標準（2000-3000文字）', help='記事の長さ')
    parser.add_argument('--tone', default='親しみやすい', help='トーン（親しみやすい/真面目/情熱的/冷静）')
    parser.add_argument('--context', type=str, help='追加コンテキスト')
    parser.add_argument('--interactive', action='store_true', help='対話形式で実行')
    
    args = parser.parse_args()
    
    # 対話形式
    if args.interactive or not args.brainstorm:
        interactive_mode()
        return
    
    # ブレインストーミングテキストを取得
    if Path(args.brainstorm).exists():
        # ファイルから読み込み
        with open(args.brainstorm, 'r', encoding='utf-8') as f:
            brainstorm_text = f.read()
        logger.info(f"ブレインストーミングをファイルから読み込みました: {args.brainstorm}")
    else:
        # 直接テキストとして使用
        brainstorm_text = args.brainstorm
    
    # ゴーストライター実行
    flow = GhostwriterFlow(provider=args.provider)
    result = flow.generate_from_brainstorm(
        brainstorm_text=brainstorm_text,
        writing_style=args.style,
        target_audience=args.audience,
        article_length=args.length,
        tone=args.tone,
        additional_context=args.context or ""
    )
    
    if result['success']:
        print("✅ 記事生成成功！")
        print(f"\nタイトル: {result['title']}")
        print(f"\n内容:\n{result['content']}\n")
        
        # ファイルに保存
        filepath = flow.save_article()
        print(f"📄 保存先: {filepath}")
    else:
        print(f"❌ 記事生成失敗: {result.get('error', '不明なエラー')}")
        sys.exit(1)


if __name__ == "__main__":
    main()
