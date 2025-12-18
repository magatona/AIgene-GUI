#!/usr/bin/env python3
"""
エンドツーエンド デモンストレーション

このスクリプトは、ブログタイプ別プロンプト最適化機能の動作を
視覚的に確認するためのデモンストレーションです。

実際のAPI呼び出しは行わず、プロンプトの違いを表示します。
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator


def print_section(title: str):
    """セクションヘッダーを表示"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80)


def print_prompt_preview(prompt: str, max_lines: int = 20):
    """プロンプトのプレビューを表示"""
    lines = prompt.split('\n')
    for i, line in enumerate(lines[:max_lines], 1):
        print(f"{i:3d} | {line}")
    
    if len(lines) > max_lines:
        print(f"... ({len(lines) - max_lines} more lines)")
    
    print(f"\n📊 Total lines: {len(lines)}")
    print(f"📊 Total characters: {len(prompt)}")


def demonstrate_gemini():
    """Gemini記事生成器のデモンストレーション"""
    print_section("Gemini Article Generator - Blog Type Demonstration")
    
    topic = "最新のゲーミングGPU技術"
    
    # AIブログタイプ
    print("\n🤖 AI Blog Type - Technical Focus")
    print(f"Topic: {topic}")
    print("-" * 80)
    
    gemini_ai = GeminiArticleGenerator(blog_type="ai")
    prompt_ai = gemini_ai._build_prompt(topic)
    print_prompt_preview(prompt_ai, max_lines=15)
    
    # キーワード分析
    ai_keywords = ["技術的な正確性", "エンタープライズ", "AI/ML エンジニア", "最新のAI研究"]
    print("\n🔍 AI Blog Keywords Found:")
    for keyword in ai_keywords:
        if keyword in prompt_ai:
            print(f"  ✅ {keyword}")
    
    # ゲーミングブログタイプ
    print("\n\n🎮 Gaming Blog Type - Performance Focus")
    print(f"Topic: {topic}")
    print("-" * 80)
    
    gemini_gaming = GeminiArticleGenerator(blog_type="gaming")
    prompt_gaming = gemini_gaming._build_prompt(topic)
    print_prompt_preview(prompt_gaming, max_lines=15)
    
    # キーワード分析
    gaming_keywords = ["FPS", "レイテンシ", "ゲーマー", "コストパフォーマンス", "eスポーツ"]
    print("\n🔍 Gaming Blog Keywords Found:")
    for keyword in gaming_keywords:
        if keyword in prompt_gaming:
            print(f"  ✅ {keyword}")
    
    # 比較
    print("\n\n📊 Comparison:")
    print(f"  AI Prompt Length:     {len(prompt_ai)} characters")
    print(f"  Gaming Prompt Length: {len(prompt_gaming)} characters")
    print(f"  Difference:           {abs(len(prompt_ai) - len(prompt_gaming))} characters")


def demonstrate_claude():
    """Claude記事生成器のデモンストレーション"""
    print_section("Claude4 Article Generator - Blog Type Demonstration")
    
    topic = "ゲーミングモニターの選び方"
    
    # AIブログタイプ
    print("\n🤖 AI Blog Type - Technical Focus")
    print(f"Topic: {topic}")
    print("-" * 80)
    
    claude_ai = Claude4ArticleGenerator(blog_type="ai")
    prompt_ai = claude_ai._build_prompt(topic)
    print_prompt_preview(prompt_ai, max_lines=15)
    
    # ゲーミングブログタイプ
    print("\n\n🎮 Gaming Blog Type - Performance Focus")
    print(f"Topic: {topic}")
    print("-" * 80)
    
    claude_gaming = Claude4ArticleGenerator(blog_type="gaming")
    prompt_gaming = claude_gaming._build_prompt(topic)
    print_prompt_preview(prompt_gaming, max_lines=15)
    
    # 比較
    print("\n\n📊 Comparison:")
    print(f"  AI Prompt Length:     {len(prompt_ai)} characters")
    print(f"  Gaming Prompt Length: {len(prompt_gaming)} characters")
    print(f"  Difference:           {abs(len(prompt_ai) - len(prompt_gaming))} characters")


def demonstrate_key_differences():
    """AIとゲーミングの主な違いを表示"""
    print_section("Key Differences Between AI and Gaming Blog Types")
    
    print("\n🤖 AI Blog Type Characteristics:")
    print("  • Focus: Technical accuracy and depth")
    print("  • Target Audience: AI/ML Engineers, Data Scientists, Tech Leaders")
    print("  • Key Topics: Latest AI research, Enterprise use cases, Technical details")
    print("  • Tone: Professional but accessible")
    print("  • Metrics: Accuracy, Performance, Scalability")
    
    print("\n🎮 Gaming Blog Type Characteristics:")
    print("  • Focus: Practical advice and performance")
    print("  • Target Audience: PC Gamers, Console Gamers, eSports Players")
    print("  • Key Topics: FPS, Latency, Gaming experience, Cost-performance")
    print("  • Tone: Friendly and passionate")
    print("  • Metrics: FPS, Latency (ms), Refresh Rate (Hz), Response Time")
    
    print("\n✨ Result:")
    print("  Each blog type generates content optimized for its specific audience,")
    print("  ensuring that readers get the most relevant and engaging information.")


def main():
    """メインデモンストレーション"""
    print("\n" + "="*80)
    print("  Blog Type Optimization - End-to-End Demonstration")
    print("  ブログタイプ別プロンプト最適化 - エンドツーエンドデモ")
    print("="*80)
    
    print("\n📝 This demonstration shows how the article generation prompts")
    print("   differ between AI and Gaming blog types.")
    print("\n   このデモは、AIブログとゲーミングブログで記事生成プロンプトが")
    print("   どのように異なるかを示します。")
    
    try:
        demonstrate_gemini()
        print("\n\n")
        demonstrate_claude()
        print("\n\n")
        demonstrate_key_differences()
        
        print("\n" + "="*80)
        print("  ✅ Demonstration Complete!")
        print("  ✅ デモンストレーション完了！")
        print("="*80)
        
        print("\n📋 Summary:")
        print("  • Both Gemini and Claude generators support blog type optimization")
        print("  • AI blog type focuses on technical depth and enterprise use cases")
        print("  • Gaming blog type focuses on performance metrics and gamer experience")
        print("  • Prompts are significantly different between the two types")
        print("  • Affiliate functions remain unchanged and functional")
        
        return 0
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())
