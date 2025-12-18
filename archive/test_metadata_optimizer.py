#!/usr/bin/env python3
"""
メタデータ最適化のテストスクリプト

WordPressMetadataOptimizerの動作確認を行います。
"""

import os
import logging
from dotenv import load_dotenv
from src.utils.wordpress_metadata_optimizer import WordPressMetadataOptimizer

# 環境変数を読み込み
load_dotenv()

# ロギング設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

logger = logging.getLogger(__name__)

def test_ai_generation():
    """AI生成テスト"""
    print("\n" + "="*80)
    print("テスト1: AI生成（正常な記事）")
    print("="*80)
    
    optimizer = WordPressMetadataOptimizer()
    
    content = """
# ゲーミングマウスの選び方完全ガイド

ゲーミングマウスは、FPSやMOBAなどの競技性の高いゲームで重要な役割を果たします。
適切なマウスを選ぶことで、エイムの精度が向上し、反応速度が改善されます。

## DPI（感度）の重要性

DPI（Dots Per Inch）は、マウスの感度を表す指標です。
高DPIマウスは、わずかな動きで大きくカーソルが移動します。

## ポーリングレートとは

ポーリングレートは、マウスがPCに位置情報を送信する頻度を表します。
1000Hzのポーリングレートは、1秒間に1000回の情報送信を意味します。

## おすすめのゲーミングマウス

1. Logitech G Pro X Superlight - 軽量で高性能
2. Razer DeathAdder V3 - エルゴノミクスデザイン
3. SteelSeries Rival 3 - コストパフォーマンス重視
"""
    
    result = optimizer.optimize_metadata("", content)
    
    print(f"\n✅ 結果:")
    print(f"  タイトル: {result['title']}")
    print(f"  スラッグ: {result['slug']}")
    print(f"  メタディスクリプション: {result['meta_description']}")
    
    # 検証
    assert len(result['title']) <= 60, "タイトルが60文字を超えています"
    assert len(result['slug']) <= 50, "スラッグが50文字を超えています"
    assert len(result['meta_description']) <= 160, "メタディスクリプションが160文字を超えています"
    
    print("\n✅ すべての検証に合格しました")

def test_json_cleaning():
    """JSONクリーニングテスト"""
    print("\n" + "="*80)
    print("テスト2: JSONクリーニング（JSON混入タイトル）")
    print("="*80)
    
    optimizer = WordPressMetadataOptimizer()
    
    dirty_title = '```json { "title": "【2025年最新】ゲーミングマウスの選び方", "slug": "gaming-mouse-guide"'
    content = """
# ゲーミングマウスの選び方

ゲーミングマウスは、FPSやMOBAなどの競技性の高いゲームで重要な役割を果たします。
"""
    
    result = optimizer.optimize_metadata(dirty_title, content)
    
    print(f"\n✅ 結果:")
    print(f"  元のタイトル: {dirty_title[:50]}...")
    print(f"  クリーニング後: {result['title']}")
    print(f"  スラッグ: {result['slug']}")
    
    # 検証
    assert '```json' not in result['title'], "タイトルにJSONブロックが残っています"
    assert '{' not in result['title'], "タイトルに中括弧が残っています"
    assert 'ゲーミングマウス' in result['title'], "タイトルに重要なキーワードが含まれていません"
    
    print("\n✅ すべての検証に合格しました")

def test_slug_validation():
    """スラッグ検証テスト"""
    print("\n" + "="*80)
    print("テスト3: スラッグ検証（日本語を含むタイトル）")
    print("="*80)
    
    optimizer = WordPressMetadataOptimizer()
    
    title = "【2025年最新】AIと機械学習の基礎"
    content = """
# AIと機械学習の基礎

人工知能（AI）と機械学習は、現代のテクノロジーにおいて重要な役割を果たしています。
"""
    
    result = optimizer.optimize_metadata(title, content)
    
    print(f"\n✅ 結果:")
    print(f"  タイトル: {result['title']}")
    print(f"  スラッグ: {result['slug']}")
    
    # 検証
    import re
    assert re.match(r'^[a-z0-9-]+$', result['slug']), "スラッグに英数字とハイフン以外の文字が含まれています"
    assert not any(ord(c) > 127 for c in result['slug']), "スラッグに日本語が含まれています"
    
    print("\n✅ すべての検証に合格しました")

def test_fallback():
    """フォールバックテスト（APIキー未設定）"""
    print("\n" + "="*80)
    print("テスト4: フォールバック処理（APIキー未設定）")
    print("="*80)
    
    # APIキーなしでオプティマイザーを作成
    optimizer = WordPressMetadataOptimizer(api_key=None)
    
    title = "ゲーミングPCの選び方"
    content = """
# ゲーミングPCの選び方

ゲーミングPCを選ぶ際は、GPU、CPU、メモリ、ストレージのバランスが重要です。
"""
    
    result = optimizer.optimize_metadata(title, content)
    
    print(f"\n✅ 結果:")
    print(f"  タイトル: {result['title']}")
    print(f"  スラッグ: {result['slug']}")
    print(f"  メタディスクリプション: {result['meta_description']}")
    
    # 検証
    assert result['title'], "タイトルが空です"
    assert result['slug'], "スラッグが空です"
    assert result['meta_description'], "メタディスクリプションが空です"
    
    print("\n✅ すべての検証に合格しました")

def test_long_content():
    """長いコンテンツのテスト"""
    print("\n" + "="*80)
    print("テスト5: 長いコンテンツ（3000文字以上）")
    print("="*80)
    
    optimizer = WordPressMetadataOptimizer()
    
    # 長いコンテンツを生成
    content = """
# AIの未来と可能性

人工知能（AI）は、私たちの生活のあらゆる側面に革命をもたらしています。
""" + ("AIは様々な分野で活用されています。" * 200)  # 長いコンテンツ
    
    result = optimizer.optimize_metadata("", content)
    
    print(f"\n✅ 結果:")
    print(f"  タイトル: {result['title']}")
    print(f"  スラッグ: {result['slug']}")
    print(f"  コンテンツ長: {len(content)}文字")
    
    # 検証
    assert result['title'], "タイトルが空です"
    assert result['slug'], "スラッグが空です"
    
    print("\n✅ すべての検証に合格しました")

def main():
    """メインテスト実行"""
    print("\n" + "="*80)
    print("メタデータ最適化テスト開始")
    print("="*80)
    
    try:
        # APIキーの確認
        api_key = os.getenv('GEMINI_API_KEY')
        if api_key:
            print(f"✅ GEMINI_API_KEY: 設定済み")
            print("   AI生成テストを実行します")
        else:
            print(f"⚠️ GEMINI_API_KEY: 未設定")
            print("   フォールバック処理のみテストします")
        
        # テスト実行
        if api_key:
            test_ai_generation()
        
        test_json_cleaning()
        test_slug_validation()
        test_fallback()
        test_long_content()
        
        print("\n" + "="*80)
        print("✅ すべてのテストが完了しました")
        print("="*80)
        
    except Exception as e:
        print(f"\n❌ テスト失敗: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
