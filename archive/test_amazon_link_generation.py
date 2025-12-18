"""
Amazonリンク生成機能のテスト
"""

import os
from src.utils.inline_product_linker import InlineProductLinker

def test_amazon_link_generation():
    """Amazonリンク生成のテスト"""
    
    # テスト用のAPIキーとアソシエイトタグ
    api_key = os.getenv("GEMINI_API_KEY", "test_key")
    partner_tag = "test-tag-22"
    
    # InlineProductLinkerを初期化
    linker = InlineProductLinker(api_key=api_key, partner_tag=partner_tag)
    
    # テストケース1: 通常の商品名
    product_name = "NVIDIA GeForce RTX 4080"
    link = linker._generate_amazon_link(product_name)
    print(f"✅ テスト1: {product_name}")
    print(f"   生成されたリンク: {link}")
    assert "amazon.co.jp" in link
    assert "tag=test-tag-22" in link
    assert "NVIDIA" in link or "GeForce" in link
    print()
    
    # テストケース2: 特殊文字を含む商品名
    product_name = "iPhone 15 Pro (256GB)"
    link = linker._generate_amazon_link(product_name)
    print(f"✅ テスト2: {product_name}")
    print(f"   生成されたリンク: {link}")
    assert "amazon.co.jp" in link
    assert "tag=test-tag-22" in link
    assert "%28" in link or "(" in link  # URLエンコードされた括弧
    print()
    
    # テストケース3: アソシエイトタグが未設定の場合
    linker_no_tag = InlineProductLinker(api_key=api_key, partner_tag="")
    product_name = "PlayStation 5"
    link = linker_no_tag._generate_amazon_link(product_name)
    print(f"✅ テスト3: アソシエイトタグ未設定")
    print(f"   生成されたリンク: {link}")
    assert link == ""  # 空文字列が返される
    print()
    
    print("🎉 すべてのテストが成功しました！")

if __name__ == "__main__":
    test_amazon_link_generation()
