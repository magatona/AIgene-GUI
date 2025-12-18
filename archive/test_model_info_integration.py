#!/usr/bin/env python3
"""
最新モデル情報統合のテスト

記事生成時に最新モデル情報が自然に含まれるかをテスト
"""

import os
import sys

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.utils.model_info_helper import ModelInfoHelper

def test_model_info_detection():
    """モデル情報検出のテスト"""
    print("=== モデル情報検出テスト ===\n")
    
    test_topics = [
        "2025年最新のAI技術動向",
        "Claude Sonnet 4.5の新機能解説", 
        "GPT-5とClaude 4.5の性能比較",
        "Pythonプログラミング入門",  # AI関連ではない
        "最新のWebデザイントレンド",  # AI関連ではない
        "Gemini 2.5 Proの活用方法"
    ]
    
    for topic in test_topics:
        should_include = ModelInfoHelper.should_include_model_info(topic)
        context = ModelInfoHelper.get_model_context_for_article(topic)
        
        print(f"トピック: {topic}")
        print(f"モデル情報含める: {'✅ Yes' if should_include else '❌ No'}")
        if context:
            print(f"コンテキスト: {context.strip()}")
        print("-" * 50)

if __name__ == "__main__":
    test_model_info_detection()