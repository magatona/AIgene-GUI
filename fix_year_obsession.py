#!/usr/bin/env python3
"""
記事生成プロンプトから「2025年」の過度な強調を削除するスクリプト
"""

import re
from pathlib import Path

def fix_file(filepath: Path):
    """ファイル内の2025年関連の表現を修正"""
    print(f"Processing: {filepath}")
    
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    
    original_content = content
    
    # 修正パターン
    replacements = [
        # タイトル例の修正
        (r'「\【2025年版】キャッチーで魅力的なタイトル', '「キャッチーで魅力的なタイトル'),
        (r'「\【2025年版】読者の心を掴むキャッチーなタイトル', '「読者の心を掴むキャッチーなタイトル'),
        
        # 最新性の表現を修正
        (r'- \*\*最新性\*\*: 最新の技術情報を含める（年号の記載は任意、トピックに応じて自然に判断）',
         '- **情報の正確性**: 公開されている情報や一般的に知られている事実に基づく'),
        
        (r'- \*\*最新性\*\*: 2025年10月時点の情報を含める',
         '- **情報の正確性**: 公開されている情報や一般的に知られている事実に基づく'),
        
        # 対象読者の修正
        (r'- 最新トレンドを追いかけたい人',
         '- 信頼できる情報を求めている人'),
        
        # タイトル作成のコツの修正
        (r'- ⚠️ 年号は任意：トピックが最新トレンドの場合のみ「\【2025年版】」等を使用（必須ではない）\n- ✅ 疑問形を使う',
         '''- ✅ 疑問形を使う'''),
        
        (r'- ✅ 緊急性を出す：「今すぐ」「最新」「話題の」',
         ''),
        
        (r'- ❌ 不要な年号：普遍的なトピックに「2025年」を無理に入れない',
         '''- ⚠️ 年号の使用：トピックが明確に最新トレンドや時事的な内容の場合のみ年号を使用
  - ✅ 良い例：「2025年のAI規制動向」「2025年発売の新型GPU」
  - ❌ 悪い例：「【2025年版】睡眠の質を上げる方法」（普遍的な内容に年号は不要）
- ❌ 過度な強調：「最新」「話題の」を多用しない'''),
        
        # プロンプトの冒頭修正
        (r'以下のトピックについて、最新技術やトレンドを楽しく紹介するブロガーとして高品質な記事を生成してください。',
         '以下のトピックについて、信頼できる情報源に基づいた高品質な記事を生成してください。'),
        
        # 記事の方向性の修正
        (r'- 実際の使用例や体験談を交えて具体的に説明',
         '- 客観的な情報と公開されているデータに基づいて説明'),
        
        (r'- 最新情報とトレンドを反映',
         ''),
        
        # 具体例の修正
        (r'- \*\*具体例\*\*: 実際の使用シーンや体験談を含める',
         '- **具体例**: 客観的な使用シーンや公開されているレビューに基づく説明'),
    ]
    
    for pattern, replacement in replacements:
        content = re.sub(pattern, replacement, content)
    
    # 空行の重複を削除
    content = re.sub(r'\n\n\n+', '\n\n', content)
    
    if content != original_content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"  ✅ Updated: {filepath}")
        return True
    else:
        print(f"  ℹ️ No changes needed: {filepath}")
        return False

def main():
    """メイン処理"""
    print("🔧 記事生成プロンプトの修正を開始します...\n")
    
    # 修正対象ファイル
    files_to_fix = [
        Path("src/generators/gemini/gemini_article_generator.py"),
        Path("src/generators/claude/claude4_article_generator.py"),
    ]
    
    updated_count = 0
    for filepath in files_to_fix:
        if filepath.exists():
            if fix_file(filepath):
                updated_count += 1
        else:
            print(f"⚠️ File not found: {filepath}")
    
    print(f"\n✅ 完了: {updated_count}個のファイルを更新しました")
    print("\n📋 変更内容:")
    print("  - 「2025年版」の過度な強調を削除")
    print("  - 「最新」「話題の」の多用を抑制")
    print("  - 年号は時事的な内容の場合のみ使用するよう変更")
    print("  - 情報の正確性を重視するよう変更")

if __name__ == "__main__":
    main()
