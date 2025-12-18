#!/usr/bin/env python3
"""
有料コンテンツ生成器の使用例

このファイルは有料コンテンツ生成器の基本的な使用方法を示します。
"""

import sys
import os
import logging

# プロジェクトルートをパスに追加
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from generators.premium_content_generator import PremiumContentGenerator

# ログ設定
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def example_how_to_content():
    """ハウツー記事の生成例"""
    try:
        # ジェネレーター初期化
        generator = PremiumContentGenerator(provider="gemini")
        
        # ハウツー記事生成
        result = generator.generate_premium_content(
            topic="副業ブログで月5万円稼ぐための完全ロードマップ",
            content_type="how_to",
            target_platform="note"
        )
        
        if result.success:
            print("✅ ハウツー記事生成成功")
            print(f"タイトル: {result.title}")
            print(f"文字数: {result.word_count}")
            print(f"品質スコア: {result.quality_score:.1f}")
            print(f"実用価値: {result.practical_value_score:.1f}")
            
            # 構造情報
            if result.structure:
                print(f"実践的手順: {len(result.structure.practical_steps)}個")
                print(f"チェックリスト: {len(result.structure.checklists)}個")
        else:
            print(f"❌ 生成失敗: {result.error}")
            
    except Exception as e:
        logger.error(f"ハウツー記事生成エラー: {e}")

def example_case_study_content():
    """ケーススタディ記事の生成例"""
    try:
        generator = PremiumContentGenerator(provider="gemini")
        
        result = generator.generate_premium_content(
            topic="フリーランスエンジニアが年収1000万円を達成した戦略",
            content_type="case_study",
            target_platform="coconala"
        )
        
        if result.success:
            print("✅ ケーススタディ生成成功")
            print(f"タイトル: {result.title}")
            print(f"文字数: {result.word_count}")
        else:
            print(f"❌ 生成失敗: {result.error}")
            
    except Exception as e:
        logger.error(f"ケーススタディ生成エラー: {e}")

def example_checklist_generation():
    """チェックリスト生成例"""
    try:
        generator = PremiumContentGenerator(provider="gemini")
        
        checklist = generator.generate_practical_checklist(
            topic="オンラインコース作成前の準備チェックリスト"
        )
        
        print("✅ チェックリスト生成成功")
        print(f"生成項目数: {len(checklist)}")
        for i, item in enumerate(checklist[:5], 1):  # 最初の5項目を表示
            print(f"  {i}. {item}")
            
    except Exception as e:
        logger.error(f"チェックリスト生成エラー: {e}")

def main():
    """メイン実行関数"""
    print("=== 有料コンテンツ生成器 使用例 ===\n")
    
    # 環境変数チェック
    if not os.getenv('GEMINI_API_KEY'):
        print("⚠️ GEMINI_API_KEY環境変数が設定されていません")
        print("実際の生成を行うには.envファイルにAPIキーを設定してください")
        return
    
    print("1. ハウツー記事生成例")
    example_how_to_content()
    
    print("\n2. ケーススタディ生成例")
    example_case_study_content()
    
    print("\n3. チェックリスト生成例")
    example_checklist_generation()

if __name__ == "__main__":
    main()