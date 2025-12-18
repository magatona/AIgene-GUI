#!/usr/bin/env python3
"""
インライン商品リンク機能のテスト - Logicoolデバイス10選

改善されたプロンプトで固有名詞と商品名を正確に捉えられるかをテスト
"""

import os
import sys
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

# テスト用の記事本文（Logicoolデバイス10選）
LOGICOOL_ARTICLE = """
# 2025年版 Logicoolおすすめデバイス10選

ゲーマーやクリエイターに人気のLogicoolから、2025年におすすめのデバイスを厳選してご紹介します。

## 1. Logitech G Pro X Superlight

プロゲーマー御用達の超軽量ゲーミングマウス。わずか63gの軽量設計で、長時間のゲームプレイでも疲れません。HERO 25Kセンサーを搭載し、最高レベルの精度を実現しています。

## 2. Logitech MX Master 3S

クリエイター向けの最高峰マウス。8000DPIセンサーと静音クリックを搭載し、快適な作業環境を提供します。マルチデバイス対応で、最大3台のデバイスを切り替えられます。

## 3. Logitech G915 TKL

テンキーレスのワイヤレスゲーミングキーボード。GLスイッチを採用し、メカニカルキーボードの打鍵感とロープロファイルの薄さを両立しています。

## 4. Logitech G Pro X Wireless

プロゲーマー向けのワイヤレスゲーミングヘッドセット。Blue VO!CEマイク技術を搭載し、クリアな音声通話を実現します。

## 5. Logitech StreamCam

配信者向けの高性能Webカメラ。1080p/60fpsの滑らかな映像と、AI搭載の自動フレーミング機能を搭載しています。

## 6. Logitech MX Keys

タイピングに最適化されたワイヤレスキーボード。バックライト付きのキーは、手の接近を感知して自動で点灯します。

## 7. Logitech G502 HERO

カスタマイズ性に優れたゲーミングマウス。11個のプログラマブルボタンと調整可能なウェイトシステムを搭載しています。

## 8. Logitech G733

カラフルなデザインが特徴のワイヤレスゲーミングヘッドセット。278gの軽量設計で、長時間の使用でも快適です。

## 9. Logitech MX Anywhere 3

コンパクトで持ち運びに便利なワイヤレスマウス。どんな表面でも使用できるDarkfieldトラッキング技術を搭載しています。

## 10. Logitech G Pro Mechanical Gaming Keyboard

プロゲーマー向けのテンキーレスキーボード。GXスイッチを採用し、高速な反応速度を実現しています。

## まとめ

Logicoolのデバイスは、ゲーマーからクリエイターまで幅広いユーザーに支持されています。自分の用途に合ったデバイスを選んで、快適な作業環境やゲーム環境を構築しましょう。
"""


def test_inline_product_linker():
    """インライン商品リンク機能のテスト"""
    print("=" * 80)
    print("🧪 インライン商品リンク機能テスト - Logicoolデバイス10選")
    print("=" * 80)
    print()
    
    # 環境変数チェック
    gemini_api_key = os.getenv("GEMINI_API_KEY")
    amazon_tag = os.getenv("AMAZON_PARTNER_TAG")
    
    if not gemini_api_key:
        print("❌ GEMINI_API_KEYが設定されていません")
        return False
    
    if not amazon_tag:
        print("⚠️ AMAZON_PARTNER_TAGが設定されていません（テストは続行しますが、リンクは生成されません）")
    
    print(f"✅ GEMINI_API_KEY: 設定済み")
    print(f"✅ AMAZON_PARTNER_TAG: {amazon_tag if amazon_tag else '未設定'}")
    print()
    
    # InlineProductLinkerをインポート
    try:
        from src.utils.inline_product_linker import InlineProductLinker
        print("✅ InlineProductLinkerをインポートしました")
    except ImportError as e:
        print(f"❌ InlineProductLinkerのインポートに失敗しました: {e}")
        return False
    
    print()
    print("-" * 80)
    print("📄 元の記事本文")
    print("-" * 80)
    print(LOGICOOL_ARTICLE[:500] + "...")
    print()
    
    # InlineProductLinkerを初期化
    try:
        linker = InlineProductLinker(api_key=gemini_api_key, partner_tag=amazon_tag)
        print("✅ InlineProductLinkerを初期化しました")
    except Exception as e:
        print(f"❌ InlineProductLinkerの初期化に失敗しました: {e}")
        return False
    
    print()
    print("-" * 80)
    print("🔍 商品名検出とリンク適用中...")
    print("-" * 80)
    print()
    
    # インライン商品リンクを適用
    try:
        linked_content, link_count = linker.apply_inline_links(LOGICOOL_ARTICLE)
        
        print()
        print("=" * 80)
        print("✅ テスト完了")
        print("=" * 80)
        print()
        print(f"📊 結果:")
        print(f"   - 適用したリンク数: {link_count}個")
        print(f"   - 元の記事の長さ: {len(LOGICOOL_ARTICLE)}文字")
        print(f"   - リンク適用後の長さ: {len(linked_content)}文字")
        print()
        
        if link_count > 0:
            print("-" * 80)
            print("🔗 リンク適用後の記事本文（最初の1000文字）")
            print("-" * 80)
            print(linked_content[:1000])
            print("...")
            print()
            
            # リンクが正しく適用されているか確認
            print("-" * 80)
            print("🔍 検出された商品名の検証")
            print("-" * 80)
            
            expected_products = [
                "Logitech G Pro X Superlight",
                "Logitech MX Master 3S",
                "Logitech G915 TKL",
                "Logitech G Pro X Wireless",
                "Logitech StreamCam",
                "Logitech MX Keys",
                "Logitech G502 HERO",
                "Logitech G733",
                "Logitech MX Anywhere 3",
                "Logitech G Pro Mechanical Gaming Keyboard"
            ]
            
            detected_count = 0
            for product in expected_products:
                # マークダウンリンク形式で存在するかチェック
                if f"[{product}]" in linked_content:
                    print(f"   ✅ {product}")
                    detected_count += 1
                else:
                    print(f"   ❌ {product} （検出されませんでした）")
            
            print()
            print(f"📊 検出率: {detected_count}/{len(expected_products)} ({detected_count/len(expected_products)*100:.1f}%)")
            print()
            
            # 期待される結果と比較
            if detected_count >= 8:  # 80%以上検出できればOK
                print("🎉 テスト成功！改善されたプロンプトで高精度な商品名検出ができています")
                return True
            elif detected_count >= 5:  # 50%以上検出できれば部分的成功
                print("⚠️ テスト部分的成功。一部の商品名が検出されませんでした")
                return True
            else:
                print("❌ テスト失敗。商品名の検出精度が低すぎます")
                return False
        else:
            print("⚠️ 商品名が1つも検出されませんでした")
            print()
            print("考えられる原因:")
            print("   1. Gemini APIの応答が期待と異なる")
            print("   2. プロンプトの改善が必要")
            print("   3. APIキーの問題")
            return False
            
    except Exception as e:
        print()
        print(f"❌ テスト中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_inline_product_linker()
    sys.exit(0 if success else 1)
