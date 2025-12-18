#!/usr/bin/env python3
"""
ゲームブログ向けバッチ記事生成スクリプト - ポケモンVS他作品クロスオーバー特集（ラプラスから）

使用方法:
    python run_pokemon_batch_from_lapras.py
    
機能:
- ラプラスから始まる残りのトピックを順番に記事生成
- Gemini 3 Pro Preview使用
- 画像生成、アフィリエイト、Google検索すべて有効
- アイキャッチ画像自動設定
- 免責事項なし、ユーザー体験重視
"""

import os
import sys
import logging
import json
from datetime import datetime
from pathlib import Path

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
from dotenv import load_dotenv

load_dotenv()

# ロガー設定
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pokemon_batch_from_lapras.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ラプラスから始まるトピック
TOPICS = [
    # ここから開始
    "【最強の盾】ラプラス VS ブロック - 氷の壁と土の壁、どちらが防御力高い？",
    "【伝説の一騎打ち】リザードン VS ホウオウ - 炎の王者決定戦、どちらが真の炎タイプ最強か？",
    "【時空を超えた対決】ディアルガ VS ドクター・フー - 時間操作の達人同士の因果律バトル",
    "【海の覇者】カイオーガ VS ポセイドン - 海を支配する神々の水没級バトル",
    "【大地の守護者】グラードン VS ガイア - 大陸を創造する力を持つ者たちの地殻変動級激突",
]

# 進捗管理ファイル
PROGRESS_FILE = "pokemon_batch_from_lapras_progress.json"

def load_progress():
    """進捗状況を読み込む"""
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.warning(f"進捗ファイルの読み込みに失敗: {e}")
    return {"completed": [], "failed": [], "last_index": 0}

def save_progress(progress):
    """進捗状況を保存"""
    try:
        with open(PROGRESS_FILE, 'w', encoding='utf-8') as f:
            json.dump(progress, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"進捗ファイルの保存に失敗: {e}")

def clear_progress():
    """進捗ファイルをクリア"""
    if os.path.exists(PROGRESS_FILE):
        os.remove(PROGRESS_FILE)
        logger.info("✨ 進捗ファイルをクリアしました")

def main():
    """メイン処理"""
    
    # 環境変数を設定（ユーザー体験重視）
    os.environ['ENABLE_DISCLAIMER_LINK'] = 'false'  # 免責事項を無効化
    os.environ['ENABLE_MID_ARTICLE_AFFILIATE'] = 'false'  # 途中アフィリエイトを無効化
    os.environ['ENABLE_END_ARTICLE_AFFILIATE'] = 'true'  # 末尾アフィリエイトは有効（まとめの後）
    os.environ['ENABLE_IMAGE_GENERATION'] = 'true'  # 画像生成を有効化
    os.environ['ENABLE_GOOGLE_SEARCH'] = 'true'  # Google検索を有効化
    os.environ['ENABLE_GAME_SERVER_TEMPLATE'] = 'true'  # ゲームサーバーテンプレートを有効化
    os.environ['ENABLE_IF_TITLE_PREFIX'] = 'true'  # 【IF考察】プレフィックスを有効化
    
    # 進捗を読み込む
    progress = load_progress()
    start_index = progress.get("last_index", 0)
    
    logger.info("=" * 80)
    logger.info("🎮 ゲームブログ - ポケモンVS他作品クロスオーバー バッチ記事生成開始（ラプラスから）")
    logger.info("=" * 80)
    logger.info(f"総トピック数: {len(TOPICS)}件")
    logger.info(f"開始位置: {start_index + 1}件目から")
    logger.info(f"ブログタイプ: gaming")
    logger.info(f"プロバイダー: gemini (Gemini 3 Pro Preview)")
    logger.info(f"画像生成: 有効（高品質モード、ポケモン明記）")
    logger.info(f"途中アフィリエイト: 無効")
    logger.info(f"末尾アフィリエイト: 有効（まとめの後）")
    logger.info(f"免責事項: 無効")
    logger.info(f"Google検索: 有効")
    logger.info(f"アイキャッチ画像: 自動設定")
    logger.info(f"タイトルプレフィックス: 【IF考察】")
    logger.info("=" * 80)
    
    # フローを初期化
    flow = MultiSourceWordPressFlow(provider="gemini", blog_type="gaming")
    
    # 各トピックを処理
    success_count = 0
    fail_count = 0
    
    for i in range(start_index, len(TOPICS)):
        topic = TOPICS[i]
        remaining = len(TOPICS) - i - 1
        
        logger.info("")
        logger.info("=" * 80)
        logger.info(f"⚔️ [{i+1}/{len(TOPICS)}] ポケモンクロスオーバー記事生成中...")
        logger.info(f"対決: {topic}")
        logger.info(f"残り: {remaining}件")
        logger.info("=" * 80)
        
        try:
            # 記事を生成・投稿
            result = flow.run_auto_flow(custom_topic=topic)
            
            if result and result.get('success'):
                success_count += 1
                progress["completed"].append(topic)
                logger.info(f"✅ [{i+1}/{len(TOPICS)}] 記事生成成功: {topic}")
            else:
                fail_count += 1
                progress["failed"].append(topic)
                logger.error(f"❌ [{i+1}/{len(TOPICS)}] 記事生成失敗: {topic}")
            
            # 進捗を保存
            progress["last_index"] = i + 1
            save_progress(progress)
            
            logger.info(f"📊 進捗: 成功 {success_count}件 / 失敗 {fail_count}件 / 残り {remaining}件")
            
        except KeyboardInterrupt:
            logger.warning("\n⚠️ ユーザーによる中断")
            logger.info(f"📊 現在の進捗: 成功 {success_count}件 / 失敗 {fail_count}件")
            logger.info("次回実行時は続きから再開されます")
            save_progress(progress)
            sys.exit(0)
            
        except Exception as e:
            fail_count += 1
            progress["failed"].append(topic)
            logger.error(f"❌ [{i+1}/{len(TOPICS)}] エラー発生: {topic}")
            logger.error(f"エラー詳細: {str(e)}", exc_info=True)
            
            # 進捗を保存
            progress["last_index"] = i + 1
            save_progress(progress)
    
    # 完了
    logger.info("")
    logger.info("=" * 80)
    logger.info("🎉 バッチ処理完了！")
    logger.info("=" * 80)
    logger.info(f"✅ 成功: {success_count}/{len(TOPICS)}件")
    logger.info(f"❌ 失敗: {fail_count}/{len(TOPICS)}件")
    logger.info("=" * 80)
    
    # 進捗ファイルをクリア
    clear_progress()

if __name__ == "__main__":
    main()
