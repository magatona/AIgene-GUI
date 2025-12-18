#!/usr/bin/env python3
"""
Gemini記事生成器の区切り文字形式テスト

JSON形式の代替として区切り文字形式を使用するテストです。
"""

import os
import logging
from dotenv import load_dotenv

# 環境変数を読み込み
load_dotenv()

# ログ設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_delimiter_format_generation():
    """区切り文字形式での記事生成テスト"""
    print("🧪 Gemini区切り文字形式テスト開始")
    
    # 環境変数チェック
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        print("❌ GEMINI_API_KEY環境変数が設定されていません")
        return
    
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        
        # 区切り文字形式用のプロンプト
        topic = "2025年最新のAIツール比較"
        
        prompt = f"""
以下のトピックについて、最新技術やトレンドを楽しく紹介するブロガーとして高品質な記事を生成してください。

トピック: {topic}

【記事の方向性】
- トピックの内容を分かりやすく、楽しく紹介
- 正確な情報を保ちつつ、親しみやすい表現を使用
- 実際の使用例や体験談を交えて具体的に説明
- 読者がワクワクするような情報を提示

【対象読者】
- AIツールに興味がある一般の方
- 最新トレンドを追いかけたい人
- 実用的な情報を求めている人

【記事の構成】
1. はじめに（なぜこの技術が注目されているのか）
2. 技術の概要（分かりやすく噛み砕いて説明）
3. 実際の使用例・活用シーン
4. メリットとデメリット（正直に）
5. 今後の展望と可能性
6. まとめ

【文体とトーン】
- フレンドリーで親しみやすい
- 専門用語は使うが、必ず分かりやすく説明
- 「です・ます」調で丁寧に
- 読者に語りかけるような自然な文章

【記事本文の要件】
- **文字数**: 2000文字以上
- **形式**: Markdown形式
- **開始**: 必ず「# [記事タイトル]」で開始

【出力形式 - 区切り文字形式】
必ず以下の区切り文字形式で出力してください。JSON形式は使用しないでください。

===TITLE===
技術的で魅力的なタイトル（最大60文字、特殊文字を含めない）

===SLUG===
appropriate-url-slug（英数字とハイフンのみ、小文字、最大50文字）

===META===
160文字以内のSEO最適化された説明

===CONTENT===
# 記事タイトル

## はじめに
記事の導入部分...

## 本文
詳細な内容...

## まとめ
記事のまとめ...

【重要】
- 区切り文字形式を厳守し、それ以外のテキストは絶対に出力しないでください
- TITLEには特殊文字やJSON構造を含めないでください
- SLUGには必ず英数字とハイフンのみを使用してください
- CONTENTは2000文字以上のMarkdown形式で記述してください
"""
        
        # モデルリスト（フォールバック対応）
        model_names = [
            "gemini-2.0-flash-exp",
            "gemini-1.5-pro-latest",
            "gemini-pro"
        ]
        
        for model_name in model_names:
            try:
                print(f"🤖 {model_name}で記事生成を試行中...")
                model = genai.GenerativeModel(model_name)
                
                response = model.generate_content(prompt)
                
                if response and hasattr(response, 'text') and response.text:
                    print(f"✅ {model_name}で生成完了")
                    print(f"レスポンス文字数: {len(response.text):,}文字")
                    
                    # 区切り文字形式の解析テスト
                    from src.generators.gemini.delimiter_parser import DelimiterParser
                    
                    result = DelimiterParser.parse_response(response.text)
                    
                    print(f"\n📊 解析結果:")
                    print(f"タイトル: {result['title']}")
                    print(f"スラッグ: {result['slug']}")
                    print(f"メタ: {result['meta_description'][:100]}...")
                    print(f"本文文字数: {len(result['content']):,}文字")
                    
                    # 生成されたレスポンスの一部を表示
                    print(f"\n📝 生成されたレスポンス（最初の500文字）:")
                    print(response.text[:500])
                    print("...")
                    
                    return result
                else:
                    print(f"⚠️ {model_name}からの応答が空でした")
                    continue
                    
            except Exception as e:
                print(f"❌ {model_name}で記事生成失敗: {e}")
                continue
        
        print("❌ すべてのモデルで記事生成に失敗しました")
        return None
        
    except Exception as e:
        print(f"❌ テスト実行中にエラーが発生しました: {e}")
        return None

if __name__ == "__main__":
    test_delimiter_format_generation()