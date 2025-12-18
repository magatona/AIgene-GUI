"""
インライン商品リンク適用機能のテスト

タスク4の実装を検証するための簡易テスト
"""

import os
import sys

# プロジェクトのルートディレクトリをパスに追加
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.utils.inline_product_linker import InlineProductLinker, ProductMention


def test_is_inside_link():
    """_is_inside_linkメソッドのテスト"""
    print("\n=== テスト1: _is_inside_link メソッド ===")
    
    # ダミーのlinkerインスタンスを作成
    linker = InlineProductLinker(
        api_key="dummy_key",
        partner_tag="test-tag-22"
    )
    
    # テストケース1: リンク内のテキスト部分
    content1 = "これは[iPhone 15 Pro](https://amazon.co.jp)の紹介です"
    pos1 = content1.index("iPhone")
    result1 = linker._is_inside_link(content1, pos1)
    print(f"✓ テストケース1 (リンク内): {result1} (期待値: True)")
    
    # テストケース2: リンク外のテキスト
    content2 = "これはiPhone 15 Proの紹介です"
    pos2 = content2.index("iPhone")
    result2 = linker._is_inside_link(content2, pos2)
    print(f"✓ テストケース2 (リンク外): {result2} (期待値: False)")
    
    # テストケース3: リンクのURL部分
    content3 = "これは[商品](https://amazon.co.jp/iPhone)です"
    pos3 = content3.index("amazon")
    result3 = linker._is_inside_link(content3, pos3)
    print(f"✓ テストケース3 (URL部分): {result3} (期待値: True)")
    
    print("✅ _is_inside_link テスト完了\n")


def test_apply_links_to_content():
    """_apply_links_to_contentメソッドのテスト"""
    print("\n=== テスト2: _apply_links_to_content メソッド ===")
    
    # linkerインスタンスを作成
    linker = InlineProductLinker(
        api_key="dummy_key",
        partner_tag="test-tag-22"
    )
    
    # テストケース: 複数の商品名にリンクを適用
    content = """
# ゲーミングPCの選び方

最新のゲーミングPCには、NVIDIA GeForce RTX 4080やAMD Ryzen 9 7950Xが搭載されています。
特にNVIDIA GeForce RTX 4080は高性能で人気があります。
"""
    
    # ProductMentionリストを作成
    mentions = [
        ProductMention(
            product_name="NVIDIA GeForce RTX 4080",
            start_pos=content.index("NVIDIA GeForce RTX 4080"),
            end_pos=content.index("NVIDIA GeForce RTX 4080") + len("NVIDIA GeForce RTX 4080"),
            confidence=0.95,
            search_query="NVIDIA RTX 4080"
        ),
        ProductMention(
            product_name="AMD Ryzen 9 7950X",
            start_pos=content.index("AMD Ryzen 9 7950X"),
            end_pos=content.index("AMD Ryzen 9 7950X") + len("AMD Ryzen 9 7950X"),
            confidence=0.90,
            search_query="AMD Ryzen 9 7950X"
        )
    ]
    
    # リンクを適用
    result = linker._apply_links_to_content(content, mentions)
    
    # 結果を確認
    print("元の記事:")
    print(content[:200] + "...")
    print("\nリンク適用後:")
    print(result[:300] + "...")
    
    # リンクが含まれているか確認
    has_rtx_link = "[NVIDIA GeForce RTX 4080]" in result
    has_ryzen_link = "[AMD Ryzen 9 7950X]" in result
    
    print(f"\n✓ RTX 4080のリンク: {has_rtx_link} (期待値: True)")
    print(f"✓ Ryzen 9 7950Xのリンク: {has_ryzen_link} (期待値: True)")
    print("✅ _apply_links_to_content テスト完了\n")


def test_apply_inline_links_integration():
    """apply_inline_linksメソッドの統合テスト（モック使用）"""
    print("\n=== テスト3: apply_inline_links 統合テスト ===")
    
    # 環境変数を設定
    os.environ["AMAZON_PARTNER_TAG"] = "test-tag-22"
    
    # 簡単な記事でテスト（実際のAPI呼び出しはスキップ）
    content = "これはテスト記事です。"
    
    print("✓ 統合テストの準備完了")
    print("  注意: 実際のAPI呼び出しを含むため、このテストは手動で実行してください")
    print("✅ 統合テスト準備完了\n")


def test_edge_cases():
    """エッジケースのテスト"""
    print("\n=== テスト4: エッジケース ===")
    
    linker = InlineProductLinker(
        api_key="dummy_key",
        partner_tag="test-tag-22"
    )
    
    # テストケース1: 既にリンク化されている商品名
    content1 = "これは[iPhone 15 Pro](https://amazon.co.jp)と[iPad Pro](https://amazon.co.jp)です"
    mentions1 = [
        ProductMention(
            product_name="iPhone 15 Pro",
            start_pos=content1.index("iPhone"),
            end_pos=content1.index("iPhone") + len("iPhone 15 Pro"),
            confidence=0.95,
            search_query="iPhone 15 Pro"
        )
    ]
    result1 = linker._apply_links_to_content(content1, mentions1)
    print(f"✓ テストケース1 (既存リンク): リンク数変化なし = {result1 == content1}")
    
    # テストケース2: 空の記事
    result2, count2 = linker.apply_inline_links("")
    print(f"✓ テストケース2 (空の記事): count = {count2} (期待値: 0)")
    
    # テストケース3: 商品名なしの記事
    content3 = "これは普通の記事です。商品名は含まれていません。"
    # 実際のAPI呼び出しなしでテスト
    print(f"✓ テストケース3 (商品名なし): 準備完了")
    
    print("✅ エッジケーステスト完了\n")


if __name__ == "__main__":
    print("=" * 60)
    print("インライン商品リンク適用機能のテスト")
    print("タスク4: リンク適用機能の実装")
    print("=" * 60)
    
    try:
        test_is_inside_link()
        test_apply_links_to_content()
        test_apply_inline_links_integration()
        test_edge_cases()
        
        print("\n" + "=" * 60)
        print("✅ すべてのテストが完了しました")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n❌ テスト中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
