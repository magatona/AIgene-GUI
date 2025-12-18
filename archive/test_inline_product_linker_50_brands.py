#!/usr/bin/env python3
"""
インライン商品リンク機能の包括的テスト - 50ブランドのゲーミングデバイス

実用的なテスト: 様々なブランドの製品名を正確に検出できるかを検証
"""

import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

# 50ブランドのゲーミングデバイスを含む実用的な記事
GAMING_DEVICES_ARTICLE = """
# 2025年版 ゲーミングデバイス完全ガイド - 50ブランド徹底比較

プロゲーマーから初心者まで、あらゆるゲーマーにおすすめのデバイスを50ブランドから厳選してご紹介します。

## マウス部門

### 超軽量マウス
Logitech G Pro X Superlightは63gの超軽量設計で、プロゲーマーに大人気です。Razer Viper V3 Proも同様に軽量で、高精度なセンサーを搭載しています。

### エルゴノミクスマウス
Razer DeathAdder V3 Proは手にフィットする形状が特徴です。SteelSeries Rival 650も快適な握り心地を提供します。

### 高DPIマウス
Corsair Dark Core RGB Proは18000DPIの高精度センサーを搭載。ASUS ROG Chakram Xはジョイスティック付きで独特の操作性を実現しています。

## キーボード部門

### メカニカルキーボード
Logitech G915 TKLはロープロファイルで薄型設計。Razer Huntsman V3 Proは光学スイッチで高速入力が可能です。

### 60%キーボード
Ducky One 3 Miniはコンパクトで持ち運びに便利。HyperX Alloy Origins 60もゲーマーに人気の60%キーボードです。

### フルサイズキーボード
Corsair K100 RGBは豪華なRGBライティングが特徴。SteelSeries Apex Pro TKLは磁気スイッチで調整可能なアクチュエーションポイントを実現しています。

## ヘッドセット部門

### ワイヤレスヘッドセット
SteelSeries Arctis Nova Proは業界最高峰のワイヤレスヘッドセット。Logitech G Pro X Wirelessもプロゲーマー御用達です。

### 有線ヘッドセット
HyperX Cloud Alpha Wirelessは長時間バッテリーが魅力。Razer BlackShark V2は7.1サラウンドサウンドを搭載しています。

### 軽量ヘッドセット
Logitech G733は278gの軽量設計。ASUS ROG Delta S Wirelessも快適な装着感を提供します。

## モニター部門

### 高リフレッシュレートモニター
ASUS ROG Swift PG259QNは360Hzの超高速リフレッシュレート。BenQ ZOWIE XL2546Kは240Hzでプロゲーマーに人気です。

### 4Kゲーミングモニター
LG UltraGear 27GN950は4K解像度で144Hz対応。Samsung Odyssey G7も湾曲ディスプレイで没入感抜群です。

### ウルトラワイドモニター
Alienware AW3423DWはOLEDパネルで美しい映像。ASUS ROG Swift PG35VQは200Hzの高リフレッシュレートを実現しています。

## チェア部門

### ゲーミングチェア
Secretlab Titan Evoは最高級のゲーミングチェア。DXRacer Formula Seriesも長時間座っても疲れにくい設計です。

### エルゴノミクスチェア
Herman Miller X Logitech G Embody Gaming Chairは究極のエルゴノミクス。noblechairs EPIC Seriesも高級感あふれるデザインです。

## マウスパッド部門

### 大型マウスパッド
SteelSeries QcK Heavy XXLは900mm×400mmの大型サイズ。Razer Gigantus V2 XXLも広々とした作業スペースを提供します。

### ハードマウスパッド
Logitech G440は低摩擦のハード素材。Corsair MM800 RGB Polaris Cloth Editionは15ゾーンのRGBライティングを搭載しています。

## その他のデバイス

### ストリーミング機器
Elgato Stream Deck XLは32個のカスタマイズ可能なキー。Elgato HD60 X外付けキャプチャカードは4K60fps対応です。

### コントローラー
Xbox Elite Wireless Controller Series 2は高級コントローラーの代名詞。Razer Wolverine V2 ChromaはRGBライティング搭載のXboxコントローラーです。

### VRヘッドセット
Meta Quest 3は最新のスタンドアロンVRヘッドセット。Valve Indexは高精度なトラッキングが特徴です。

### ゲーミングノートPC
ASUS ROG Zephyrus G14は薄型軽量で高性能。Razer Blade 15も洗練されたデザインが魅力です。

### デスクトップPC
Alienware Aurora R15は圧倒的なパフォーマンス。NZXT H1は省スペースで高性能なゲーミングPCです。

### グラフィックボード
NVIDIA GeForce RTX 4090は最高峰のGPU。AMD Radeon RX 7900 XTXもコストパフォーマンスに優れています。

### CPU
Intel Core i9-14900Kは24コアの高性能CPU。AMD Ryzen 9 7950X3Dはゲーミング性能に特化しています。

### メモリ
Corsair Vengeance RGB Pro 32GBは美しいRGBライティング。G.Skill Trident Z5 RGB 64GBは高速DDR5メモリです。

### ストレージ
Samsung 990 PRO 2TBは超高速NVMe SSD。WD Black SN850X 4TBも大容量で高速です。

### 電源ユニット
Corsair RM1000xは1000Wの大容量電源。EVGA SuperNOVA 850 G6も高効率で安定した電力供給を実現しています。

### ケース
NZXT H510 Eliteは美しいガラスパネル。Lian Li O11 Dynamic EVOも人気の高いケースです。

### 冷却システム
Corsair iCUE H150i Elite Capellixは360mm簡易水冷。Noctua NH-D15は空冷最強クラスのCPUクーラーです。

### ケーブル
CableMod Pro ModMesh Cable Kitは美しいスリーブケーブル。ASUS ROG Strix Helios GX601も高品質なケーブルマネジメントを提供します。

## まとめ

2025年のゲーミングデバイス市場は、多様なブランドから革新的な製品が登場しています。自分のプレイスタイルや予算に合わせて、最適なデバイスを選びましょう。
"""


def test_50_brands():
    """50ブランドのゲーミングデバイステスト"""
    print("=" * 80)
    print("🧪 インライン商品リンク機能 - 50ブランド包括的テスト")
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
    
    # InlineProductLinkerをインポート
    try:
        from src.utils.inline_product_linker import InlineProductLinker
        print("✅ InlineProductLinkerをインポートしました")
    except ImportError as e:
        print(f"❌ InlineProductLinkerのインポートに失敗しました: {e}")
        return False
    
    print()
    print("-" * 80)
    print("📄 テスト記事情報")
    print("-" * 80)
    print(f"記事の長さ: {len(GAMING_DEVICES_ARTICLE)}文字")
    print(f"記事のセクション数: {GAMING_DEVICES_ARTICLE.count('##')}個")
    print()
    
    # 期待される商品名リスト（50ブランド以上）
    expected_products = [
        # マウス
        "Logitech G Pro X Superlight",
        "Razer Viper V3 Pro",
        "Razer DeathAdder V3 Pro",
        "SteelSeries Rival 650",
        "Corsair Dark Core RGB Pro",
        "ASUS ROG Chakram X",
        
        # キーボード
        "Logitech G915 TKL",
        "Razer Huntsman V3 Pro",
        "Ducky One 3 Mini",
        "HyperX Alloy Origins 60",
        "Corsair K100 RGB",
        "SteelSeries Apex Pro TKL",
        
        # ヘッドセット
        "SteelSeries Arctis Nova Pro",
        "Logitech G Pro X Wireless",
        "HyperX Cloud Alpha Wireless",
        "Razer BlackShark V2",
        "Logitech G733",
        "ASUS ROG Delta S Wireless",
        
        # モニター
        "ASUS ROG Swift PG259QN",
        "BenQ ZOWIE XL2546K",
        "LG UltraGear 27GN950",
        "Samsung Odyssey G7",
        "Alienware AW3423DW",
        "ASUS ROG Swift PG35VQ",
        
        # チェア
        "Secretlab Titan Evo",
        "DXRacer Formula Series",
        "Herman Miller X Logitech G Embody Gaming Chair",
        "noblechairs EPIC Series",
        
        # マウスパッド
        "SteelSeries QcK Heavy XXL",
        "Razer Gigantus V2 XXL",
        "Logitech G440",
        "Corsair MM800 RGB Polaris Cloth Edition",
        
        # ストリーミング
        "Elgato Stream Deck XL",
        "Elgato HD60 X",
        
        # コントローラー
        "Xbox Elite Wireless Controller Series 2",
        "Razer Wolverine V2 Chroma",
        
        # VR
        "Meta Quest 3",
        "Valve Index",
        
        # ノートPC
        "ASUS ROG Zephyrus G14",
        "Razer Blade 15",
        
        # デスクトップPC
        "Alienware Aurora R15",
        "NZXT H1",
        
        # GPU
        "NVIDIA GeForce RTX 4090",
        "AMD Radeon RX 7900 XTX",
        
        # CPU
        "Intel Core i9-14900K",
        "AMD Ryzen 9 7950X3D",
        
        # メモリ
        "Corsair Vengeance RGB Pro 32GB",
        "G.Skill Trident Z5 RGB 64GB",
        
        # ストレージ
        "Samsung 990 PRO 2TB",
        "WD Black SN850X 4TB",
        
        # 電源
        "Corsair RM1000x",
        "EVGA SuperNOVA 850 G6",
        
        # ケース
        "NZXT H510 Elite",
        "Lian Li O11 Dynamic EVO",
        
        # 冷却
        "Corsair iCUE H150i Elite Capellix",
        "Noctua NH-D15",
        
        # ケーブル
        "CableMod Pro ModMesh Cable Kit",
        "ASUS ROG Strix Helios GX601",
    ]
    
    print(f"期待される商品数: {len(expected_products)}個")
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
        linked_content, link_count = linker.apply_inline_links(GAMING_DEVICES_ARTICLE)
        
        print()
        print("=" * 80)
        print("✅ テスト完了")
        print("=" * 80)
        print()
        print(f"📊 結果:")
        print(f"   - 適用したリンク数: {link_count}個")
        print(f"   - 期待される商品数: {len(expected_products)}個")
        print(f"   - 元の記事の長さ: {len(GAMING_DEVICES_ARTICLE)}文字")
        print(f"   - リンク適用後の長さ: {len(linked_content)}文字")
        print()
        
        if link_count > 0:
            print("-" * 80)
            print("🔍 検出された商品名の検証")
            print("-" * 80)
            
            detected_count = 0
            not_detected = []
            
            for product in expected_products:
                # マークダウンリンク形式で存在するかチェック
                if f"[{product}]" in linked_content:
                    print(f"   ✅ {product}")
                    detected_count += 1
                else:
                    print(f"   ❌ {product}")
                    not_detected.append(product)
            
            print()
            print(f"📊 検出率: {detected_count}/{len(expected_products)} ({detected_count/len(expected_products)*100:.1f}%)")
            print()
            
            if not_detected:
                print("-" * 80)
                print("⚠️ 検出されなかった商品")
                print("-" * 80)
                for i, product in enumerate(not_detected[:10], 1):  # 最初の10個のみ表示
                    print(f"   {i}. {product}")
                if len(not_detected) > 10:
                    print(f"   ... 他 {len(not_detected) - 10}個")
                print()
            
            # ブランド別の検出率を計算
            print("-" * 80)
            print("📊 ブランド別検出率")
            print("-" * 80)
            
            brands = {}
            for product in expected_products:
                brand = product.split()[0]  # 最初の単語をブランド名とする
                if brand not in brands:
                    brands[brand] = {"total": 0, "detected": 0}
                brands[brand]["total"] += 1
                if f"[{product}]" in linked_content:
                    brands[brand]["detected"] += 1
            
            for brand, stats in sorted(brands.items()):
                rate = stats["detected"] / stats["total"] * 100
                status = "✅" if rate >= 80 else "⚠️" if rate >= 50 else "❌"
                print(f"   {status} {brand}: {stats['detected']}/{stats['total']} ({rate:.0f}%)")
            
            print()
            
            # 総合評価
            overall_rate = detected_count / len(expected_products) * 100
            
            if overall_rate >= 80:
                print("🎉 テスト成功！50ブランドのゲーミングデバイスで高精度な検出ができています")
                print(f"   検出率: {overall_rate:.1f}% (80%以上)")
                return True
            elif overall_rate >= 60:
                print("⚠️ テスト部分的成功。一部の商品名が検出されませんでした")
                print(f"   検出率: {overall_rate:.1f}% (60%以上)")
                return True
            else:
                print("❌ テスト失敗。商品名の検出精度が低すぎます")
                print(f"   検出率: {overall_rate:.1f}% (60%未満)")
                return False
        else:
            print("❌ 商品名が1つも検出されませんでした")
            return False
            
    except Exception as e:
        print()
        print(f"❌ テスト中にエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_50_brands()
    sys.exit(0 if success else 1)
