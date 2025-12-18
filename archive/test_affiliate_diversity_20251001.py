#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Test the diversity of the new affiliate recommendation system."""

import os
import sys

# Add project root to the path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.append(project_root)

from src.utils.affiliate_helper import generate_affiliate_recommendations_for_gui

def main():
    """Run diversity tests."""
    print("--- Testing with Smart Home article... ---")
    article_title_1 = "Automate Your Life with a Smart Home! Top Gadget Recommendations"
    article_body_1 = """
    A smart home can make our lives more comfortable and convenient.
    From automatic lighting to voice-controlled appliances, the possibilities are endless.
    This article introduces recommended gadgets to get you started with a smart home.
    There are various devices like SwitchBot, Philips Hue, and Google Nest.
    """
    
    recommendations_1 = generate_affiliate_recommendations_for_gui(
        article_title=article_title_1,
        article_body=article_body_1,
        blog_type="ai"
    )
    
    if recommendations_1 and recommendations_1.selections:
        print("(Success) First recommendation generated:")
        for i, sel in enumerate(recommendations_1.selections):
            print(f"  {i+1}. {sel.product.name}")
    else:
        print("(Failure) Failed to generate first recommendation.")

    print("\n" + "-"*20 + "\n")

    print("--- Testing with Cooking Recipe article... ---")
    article_title_2 = "Easy and Delicious Recipe for the Weekend"
    article_body_2 = """
    Why not take some time on the weekend to try a delicious new recipe?
    This article introduces a simple yet luxurious recipe using convenient cooking tools
    like a T-fal pot, a Kai knife, and a Braun hand blender.
    Let's have a wonderful weekend with delicious food.
    """
    
    recommendations_2 = generate_affiliate_recommendations_for_gui(
        article_title=article_title_2,
        article_body=article_body_2,
        blog_type="ai"
    )
    
    if recommendations_2 and recommendations_2.selections:
        print("(Success) Second recommendation generated:")
        for i, sel in enumerate(recommendations_2.selections):
            print(f"  {i+1}. {sel.product.name}")
    else:
        print("(Failure) Failed to generate second recommendation.")

    print("\n" + "="*50 + "\n")
    
    # 同じ記事で複数回テスト（多様性確認）
    print("=== 🎯 AI多様性テスト: 同じ記事で3回推薦 ===")
    
    for test_num in range(1, 4):
        print(f"\n--- {test_num}回目の推薦 ---")
        recommendations = generate_affiliate_recommendations_for_gui(
            article_title=article_title_1,
            article_body=article_body_1,
            blog_type="ai"
        )
        
        if recommendations and recommendations.selections:
            for i, selection in enumerate(recommendations.selections, 1):
                print(f"{i}. {selection.product.name}")
        else:
            print("推薦結果なし")
    
    print("\n=== ✅ AI多様性テスト完了 ===")
    print("各回で異なる商品が推薦されていれば、AI多様性機能が正常に動作しています。")

if __name__ == "__main__":
    main()