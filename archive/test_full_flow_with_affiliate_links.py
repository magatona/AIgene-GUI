#!/usr/bin/env python3
"""
完全フローテスト - アフィリエイトリンク統合版

記事生成からWordPress投稿形式までの一連のフローをテスト
"""

import os
import sys
import json
from datetime import datetime
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()


def test_full_flow():
    """完全フローのテスト"""
    print("=" * 80)
    print("🧪 完全フローテスト - アフィリエイトリンク統合版")
    print("=" * 80)
    print()
    
    # 環境変数チェック
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    amazon_tag = os.getenv("AMAZON_PARTNER_TAG")
    
    if not gemini_api_key:
        print("❌ GEMINI_API_KEYが設定されていません")
        return False
    
    print(f"✅ GEMINI_API_KEY: 設定済み")
    print(f"✅ AMAZON_PARTNER_TAG: {amazon_tag if amazon_tag else '未設定'}")
    print()
    
    # テストケース
    test_cases = [
        {
            "name": "AIブログ - Gemini",
            "provider": "gemini",
            "blog_type": "ai",
            "topic": "2025年のAI技術トレンド - ChatGPT、Gemini、Claudeの比較"
        },
        {
            "name": "ゲーミングブログ - Gemini",
            "provider": "gemini",
            "blog_type": "gaming",
            "topic": "2025年版 おすすめゲーミングマウス5選"
        }
    ]
    
    results = []
    
    for i, test_case in enumerate(test_cases, 1):
        print("-" * 80)
        print(f"テストケース {i}/{len(test_cases)}: {test_case['name']}")
        print("-" * 80)
        print(f"プロバイダー: {test_case['provider']}")
        print(f"ブログタイプ: {test_case['blog_type']}")
        print(f"トピック: {test_case['topic']}")
        print()
        
        try:
            # 記事生成器をインポート
            if test_case['provider'] == 'gemini':
                from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
                generator = GeminiArticleGenerator(blog_type=test_case['blog_type'])
            else:
                from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
                generator = Claude4ArticleGenerator(blog_type=test_case['blog_type'])
            
            print(f"✅ {test_case['provider']}記事生成器を初期化しました")
            print()
            
            # 記事生成
            print("🤖 記事生成中...")
            result = generator.generate_article(test_case['topic'])
            
            if not result.success:
                print(f"❌ 記事生成に失敗しました: {result.error}")
                results.append({
                    "test_case": test_case['name'],
                    "success": False,
                    "error": result.error
                })
                continue
            
            print(f"✅ 記事生成完了")
            print(f"   タイトル: {result.title}")
            print(f"   文字数: {len(result.content)}文字")
            print()
            
            # アフィリエイトリンクの検出
            print("🔍 アフィリエイトリンクの検出中...")
            affiliate_links = []
            import re
            
            # Markdownリンクのパターン: [テキスト](URL)
            link_pattern = r'\[([^\]]+)\]\((https://www\.amazon\.co\.jp/[^\)]+)\)'
            matches = re.findall(link_pattern, result.content)
            
            for link_text, link_url in matches:
                if amazon_tag and amazon_tag in link_url:
                    affiliate_links.append({
                        "text": link_text,
                        "url": link_url
                    })
            
            print(f"✅ {len(affiliate_links)}個のアフィリエイトリンクを検出しました")
            
            if affiliate_links:
                print()
                print("検出されたアフィリエイトリンク:")
                for j, link in enumerate(affiliate_links[:5], 1):  # 最初の5個のみ表示
                    print(f"   {j}. {link['text']}")
                if len(affiliate_links) > 5:
                    print(f"   ... 他 {len(affiliate_links) - 5}個")
            else:
                print("⚠️ アフィリエイトリンクが検出されませんでした")
            
            print()
            
            # WordPress投稿形式に変換
            print("📝 WordPress投稿形式に変換中...")
            
            # MarkdownをHTMLに変換（簡易版）
            html_content = result.content
            
            # 見出しの変換
            html_content = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html_content, flags=re.MULTILINE)
            html_content = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html_content, flags=re.MULTILINE)
            html_content = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html_content, flags=re.MULTILINE)
            
            # リンクの変換
            html_content = re.sub(r'\[([^\]]+)\]\(([^\)]+)\)', r'<a href="\2">\1</a>', html_content)
            
            # 段落の変換
            paragraphs = html_content.split('\n\n')
            html_paragraphs = []
            for para in paragraphs:
                para = para.strip()
                if para and not para.startswith('<h') and not para.startswith('<ul') and not para.startswith('<ol'):
                    html_paragraphs.append(f'<p>{para}</p>')
                else:
                    html_paragraphs.append(para)
            
            html_content = '\n\n'.join(html_paragraphs)
            
            # WordPress投稿データ
            wp_post_data = {
                "title": result.title,
                "content": html_content,
                "slug": result.slug,
                "meta_description": result.meta_description,
                "status": "draft",
                "categories": ["AI・テック"] if test_case['blog_type'] == 'ai' else ["ゲーミング"],
                "tags": ["AI", "技術", "2025年"] if test_case['blog_type'] == 'ai' else ["ゲーミング", "デバイス", "レビュー"],
                "affiliate_links_count": len(affiliate_links),
                "generated_at": datetime.now().isoformat(),
                "provider": test_case['provider'],
                "blog_type": test_case['blog_type']
            }
            
            # ファイルに保存
            output_filename = f"wp_post_{test_case['blog_type']}_{test_case['provider']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(output_filename, 'w', encoding='utf-8') as f:
                json.dump(wp_post_data, f, ensure_ascii=False, indent=2)
            
            print(f"✅ WordPress投稿データを保存しました: {output_filename}")
            print()
            
            # Markdown形式でも保存
            md_filename = f"article_{test_case['blog_type']}_{test_case['provider']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
            with open(md_filename, 'w', encoding='utf-8') as f:
                f.write(f"# {result.title}\n\n")
                f.write(f"**生成日時**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"**プロバイダー**: {test_case['provider']}\n")
                f.write(f"**ブログタイプ**: {test_case['blog_type']}\n")
                f.write(f"**アフィリエイトリンク数**: {len(affiliate_links)}個\n\n")
                f.write("---\n\n")
                f.write(result.content)
            
            print(f"✅ Markdown記事を保存しました: {md_filename}")
            print()
            
            # 結果サマリー
            print("📊 結果サマリー:")
            print(f"   タイトル: {result.title}")
            print(f"   文字数: {len(result.content)}文字")
            print(f"   アフィリエイトリンク数: {len(affiliate_links)}個")
            print(f"   WordPress投稿ファイル: {output_filename}")
            print(f"   Markdown記事ファイル: {md_filename}")
            print()
            
            results.append({
                "test_case": test_case['name'],
                "success": True,
                "title": result.title,
                "content_length": len(result.content),
                "affiliate_links_count": len(affiliate_links),
                "wp_file": output_filename,
                "md_file": md_filename
            })
            
        except Exception as e:
            print(f"❌ テスト中にエラーが発生しました: {e}")
            import traceback
            traceback.print_exc()
            results.append({
                "test_case": test_case['name'],
                "success": False,
                "error": str(e)
            })
    
    # 最終結果
    print()
    print("=" * 80)
    print("📊 最終結果")
    print("=" * 80)
    print()
    
    success_count = sum(1 for r in results if r['success'])
    total_count = len(results)
    
    print(f"成功: {success_count}/{total_count}")
    print()
    
    for i, result in enumerate(results, 1):
        status = "✅" if result['success'] else "❌"
        print(f"{status} {i}. {result['test_case']}")
        
        if result['success']:
            print(f"      タイトル: {result['title']}")
            print(f"      文字数: {result['content_length']}文字")
            print(f"      アフィリエイトリンク: {result['affiliate_links_count']}個")
            print(f"      WordPress投稿ファイル: {result['wp_file']}")
            print(f"      Markdown記事ファイル: {result['md_file']}")
        else:
            print(f"      エラー: {result.get('error', '不明')}")
        print()
    
    # 総合評価
    if success_count == total_count:
        print("🎉 全てのテストが成功しました！")
        print()
        print("次のステップ:")
        print("1. 生成されたMarkdownファイルを確認")
        print("2. アフィリエイトリンクが正しく適用されているか確認")
        print("3. WordPress投稿JSONファイルを確認")
        print("4. 実際のWordPressに投稿してテスト")
        return True
    else:
        print(f"⚠️ {total_count - success_count}個のテストが失敗しました")
        return False


if __name__ == "__main__":
    success = test_full_flow()
    sys.exit(0 if success else 1)
