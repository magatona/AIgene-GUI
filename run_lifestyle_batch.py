#!/usr/bin/env python3
"""
生活お得情報ブログ向けバッチ記事生成スクリプト

使用方法:
    python run_lifestyle_batch.py
    
機能:
- 50個のトピックを順番に記事生成
- 画像生成、アフィリエイト、Google検索すべて有効
- 途中で止めても、次回は続きから再開可能
- 各記事の生成結果をログに記録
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
        logging.FileHandler('lifestyle_batch.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 生活お得情報ブログ向けトピック50選
TOPICS = [
    # 家電
    "【2025年版】新生活で揃えたい！Amazonで買えるおしゃれ＆高機能なキッチン家電10選",
    "忙しいあなたの味方！家事の時間を半分にする最新時短家電おすすめ15選",
    "電気代を賢く節約！省エネ性能で選ぶおすすめ家電ランキングTOP5",
    "一人暮らしの部屋を快適に！コンパクトで便利な小型家電まとめ",
    "【QOL爆上がり】買ってよかった！生活が豊かになるスマートホーム製品7選",
    "花粉・梅雨の時期に大活躍！部屋干しの悩みを解決する衣類乾燥除湿機徹底比較",
    "もう手放せない！テレワークが捗るデスク周り快適ガジェット8選",
    "本格的な味を自宅で！おすすめのコーヒーメーカー＆関連グッズ",
    "髪がサラツヤになる！高級ドライヤー比較レビューと選び方のポイント",
    "週末はおうちで映画館気分！高コスパなプロジェクターとスピーカーの選び方",
    
    # 日用品・雑貨
    "【ストック必須】Amazon定期おトク便で賢く節約！おすすめ日用品リスト",
    "掃除のプロが推薦！汚れがみるみる落ちる最強お掃除グッズ12選",
    "もう収納に困らない！Amazonで買えるシンデレラフィット収納術＆便利アイテム",
    "睡眠の質を上げる！専門家が選ぶ安眠・快眠グッズおすすめ10選",
    "【防災のプロ監修】いざという時に役立つ！Amazonで揃える防災グッズ完全ガイド",
    "オーガニック＆ナチュラル志向の人へ。安心して使える日用品ブランドまとめ",
    "毎日のバスタイムを贅沢に。人気ブランドの入浴剤・バスグッズ比較",
    "賃貸でもOK！壁を傷つけずにできるDIYインテリアグッズ",
    "環境にやさしい暮らしを始めよう。サステナブルな日用品・エコグッズ特集",
    "面倒なアイロンがけから解放！シワになりにくい衣類＆スチーマー紹介",
    
    # 食品・飲料
    "【リピート確定】Amazonでしか買えない！隠れた絶品お取り寄せグルメ",
    "忙しい日の救世主！温めるだけで美味しいレトルト・冷凍食品ランキング",
    "ダイエット中でも安心！罪悪感ゼロのヘルシースナック＆スイーツ20選",
    "全国のラーメン好き必見！有名店の味を自宅で楽しめるお取り寄せラーメン",
    "【訳ありでお得】味は一級品！フードロス削減にも貢献できるお得な食品",
    "毎日の健康習慣に。目的別で選ぶプロテイン・サプリメントガイド",
    "ちょっと贅沢な週末に。世界各国のワイン・クラフトビール飲み比べセット",
    "子どもも喜ぶ！無添加・オーガニック素材にこだわったお菓子",
    "料理の幅が広がる！世界中の珍しい調味料・スパイス特集",
    "水出しで簡単！夏にゴクゴク飲みたい美味しいお茶・ハーブティー",
    
    # 美容・健康
    "【30代からのスキンケア】Amazonで高評価！エイジングケアにおすすめの化粧品",
    "自宅で簡単セルフケア。美容のプロが愛用するおすすめ美容家電",
    "メンズ美容の始め方。初心者でも使いやすいスキンケア・ヘアケア製品",
    "理想のボディラインへ！宅トレが捗るトレーニンググッズ＆ウェア",
    "話題の韓国コスメ！Amazonで買える人気ブランドの実力レビュー",
    
    # 趣味・レジャー
    "【初心者必見】ソロキャンプを始めるための道具一式、Amazonで全部揃う！",
    "おうち時間を有効活用！新しい趣味が見つかる大人のための学習キット",
    "愛犬・愛猫が喜ぶ！ペットが夢中になる最新おもちゃ＆便利グッズ",
    "読書好きにおすすめ！Kindle Paperwhiteの魅力と活用術",
    "ガーデニングを始めよう！初心者向けプランター菜園キット",
    
    # ファッション
    "【高見えプチプラ】Amazonで買える！オンオフ使えるきれいめファッションアイテム",
    "雨の日もおしゃれに！機能性抜群のレインシューズ＆レイングッズ",
    "旅行好き必見！パッキングが楽になるトラベルポーチ＆便利グッズ",
    "冷えは万病のもと！冬を乗り切るあったかインナー＆防寒グッズ",
    "Amazonで試着できる！Prime Try Before You Buy活用術とおすすめブランド",
    
    # 季節のイベント
    "【夏本番】猛暑を乗り切る！ひんやり冷感グッズ＆暑さ対策アイテム",
    "年末の大掃除はこれで決まり！Amazonで揃える大掃除パーフェクトセット",
    "おうちで楽しむクリスマス。飾り付けからプレゼントまでAmazonで準備！",
    "新年の目標達成をサポート！手帳・カレンダー・自己啓発本特集",
    "母の日・父の日に感謝を伝えよう。Amazonギフトで選ぶ気の利いたプレゼント",
]

# 進捗管理ファイル
PROGRESS_FILE = "lifestyle_batch_progress.json"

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

def main():
    """メイン処理"""
    logger.info("=" * 80)
    logger.info("🚀 生活お得情報ブログ バッチ記事生成開始")
    logger.info("=" * 80)
    logger.info(f"総トピック数: {len(TOPICS)}件")
    logger.info(f"ブログタイプ: lifestyle")
    logger.info(f"プロバイダー: gemini")
    logger.info(f"画像生成: 有効")
    logger.info(f"アフィリエイト: 有効")
    logger.info(f"Google検索: 有効")
    logger.info("=" * 80)
    
    # 進捗を読み込む
    progress = load_progress()
    start_index = progress["last_index"]
    
    if start_index > 0:
        logger.info(f"📌 前回の続きから再開します（{start_index + 1}件目から）")
    
    # 統計情報
    total = len(TOPICS)
    success_count = len(progress["completed"])
    failed_count = len(progress["failed"])
    
    try:
        # 各トピックを順番に処理
        for i in range(start_index, total):
            topic = TOPICS[i]
            current = i + 1
            remaining = total - current
            
            logger.info("")
            logger.info("=" * 80)
            logger.info(f"📝 [{current}/{total}] 記事生成中...")
            logger.info(f"トピック: {topic}")
            logger.info(f"残り: {remaining}件")
            logger.info("=" * 80)
            
            try:
                # MultiSourceWordPressFlowを使用（GUIと同じフロー）
                flow = MultiSourceWordPressFlow(
                    provider="gemini",
                    blog_type="lifestyle"
                )
                
                # 記事生成実行
                success = flow.run_auto_flow(custom_topic=topic)
                
                if success:
                    logger.info(f"✅ [{current}/{total}] 記事生成成功: {topic}")
                    progress["completed"].append({
                        "index": i,
                        "topic": topic,
                        "timestamp": datetime.now().isoformat()
                    })
                    success_count += 1
                    
                    # 成功した場合のみ進捗を進める
                    progress["last_index"] = i + 1
                    save_progress(progress)
                else:
                    logger.error(f"❌ [{current}/{total}] 記事生成失敗: {topic}")
                    logger.error(f"⚠️ 処理を停止します。失敗したトピックは未完了として記録されます。")
                    
                    # 失敗したトピックを記録
                    progress["failed"].append({
                        "index": i,
                        "topic": topic,
                        "timestamp": datetime.now().isoformat(),
                        "error": "記事生成に失敗しました"
                    })
                    failed_count += 1
                    
                    # last_indexは更新しない（次回は失敗したトピックから再開）
                    save_progress(progress)
                    
                    # 処理を停止
                    logger.info(f"📊 現在の進捗: 成功 {success_count}件 / 失敗 {failed_count}件")
                    logger.info("💡 次回実行時は失敗したトピックから再開されます")
                    sys.exit(1)
                
            except Exception as e:
                logger.error(f"❌ [{current}/{total}] エラー発生: {topic}")
                logger.error(f"エラー詳細: {e}", exc_info=True)
                logger.error(f"⚠️ 処理を停止します。失敗したトピックは未完了として記録されます。")
                
                # 失敗したトピックを記録
                progress["failed"].append({
                    "index": i,
                    "topic": topic,
                    "timestamp": datetime.now().isoformat(),
                    "error": str(e)
                })
                failed_count += 1
                
                # last_indexは更新しない（次回は失敗したトピックから再開）
                save_progress(progress)
                
                # 処理を停止
                logger.info(f"📊 現在の進捗: 成功 {success_count}件 / 失敗 {failed_count}件")
                logger.info("💡 次回実行時は失敗したトピックから再開されます")
                sys.exit(1)
            
            # 進捗状況を表示
            logger.info(f"📊 進捗: 成功 {success_count}件 / 失敗 {failed_count}件 / 残り {remaining}件")
    
    except KeyboardInterrupt:
        logger.info("")
        logger.info("⚠️ ユーザーによって中断されました")
        logger.info(f"📊 現在の進捗: 成功 {success_count}件 / 失敗 {failed_count}件")
        logger.info("💡 次回実行時は続きから再開されます")
        sys.exit(0)
    
    # 最終結果
    logger.info("")
    logger.info("=" * 80)
    logger.info("🎉 バッチ処理完了！")
    logger.info("=" * 80)
    logger.info(f"✅ 成功: {success_count}/{total}件")
    logger.info(f"❌ 失敗: {failed_count}/{total}件")
    
    if progress["failed"]:
        logger.info("")
        logger.info("失敗したトピック:")
        for item in progress["failed"]:
            logger.info(f"  - {item['topic']}")
    
    logger.info("=" * 80)
    
    # 完了したら進捗ファイルを削除（次回は最初から）
    if os.path.exists(PROGRESS_FILE):
        os.remove(PROGRESS_FILE)
        logger.info("✨ 進捗ファイルをクリアしました")

if __name__ == "__main__":
    main()
