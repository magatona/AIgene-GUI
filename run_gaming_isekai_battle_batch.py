#!/usr/bin/env python3
"""
ゲームブログ向けバッチ記事生成スクリプト - ゲームキャラ異世界対決特集

使用方法:
    python run_gaming_isekai_battle_batch.py
    
機能:
- 50個のゲームキャラ異世界対決トピックを順番に記事生成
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
        logging.FileHandler('gaming_isekai_battle_batch.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ゲームキャラ異世界対決トピック（テスト用：最初の3記事のみ）
TOPICS = [
    # RPG主人公 vs 異世界勇者
    "【異世界転移】クラウド（FF7）が転スラ世界に召喚されたら？リムルとの共闘・対決シミュレーション",
    "【勇者対決】ドラクエ勇者 vs このすば世界 - レベル99勇者が異世界に転生したら無双できる？",
    "【最強議論】キリト（SAO）がオーバーロード世界に転移したら生き残れるか徹底検証",
]

# 全50トピック（後で使用）
"""
TOPICS_FULL = [
    "【異世界召喚】リンク（ゼルダ）がリゼロ世界に - 死に戻りなしでどこまで攻略できる？",
    "【転生バトル】ペルソナ主人公が無職転生世界に転生したら最強説を検証",
    
    # アクション系 vs 異世界
    "【デビルハンター】ダンテ（DMC）が盾の勇者世界に召喚 - 波を一人で防げるか？",
    "【スパルタン】マスターチーフが異世界魔王世界に転移したらどうなる？",
    "【忍者】リュウ・ハヤブサが転スラ世界に - 魔物の国で最強の忍者誕生？",
    "【ハンター】モンハンハンターがゴブリンスレイヤー世界に - 装備と戦術で異世界制覇",
    "【傭兵】スネーク（MGS）が幼女戦記世界に転生 - ステルス戦術で戦争を変える",
    
    # 格闘ゲーム vs 異世界
    "【格闘王】リュウ（ストリートファイター）が異世界格闘技大会に参戦したら",
    "【鉄拳】三島一八が転生したら魔王になれる？異世界での風間流空手の可能性",
    "【餓狼伝説】テリー・ボガードが異世界酒場で喧嘩したら伝説になる説",
    "【KOF】草薙京の炎が異世界魔法より強い？火属性最強決定戦",
    "【ギルティギア】ソルが異世界に召喚されたら魔王より強い件",
    
    # シューティング vs 異世界
    "【スペースマリーン】ドゥームスレイヤーが異世界魔王軍と戦ったら一方的虐殺に",
    "【ガンマン】マックス・ペインが異世界ガンアクション - バレットタイムで無双",
    "【エージェント】47（ヒットマン）が異世界暗殺者ギルドに入ったら頂点に",
    "【傭兵】サム・フィッシャーが異世界スパイ活動 - ステルス技術で情報戦制覇",
    "【ソルジャー】B.J.ブラスコヴィッツが異世界ナチスと戦う異色クロスオーバー",
    
    # ホラーゲーム vs 異世界
    "【バイオハザード】レオンが異世界ゾンビパンデミックを解決する方法",
    "【サイレントヒル】ジェームズが異世界の闇に挑む心理ホラー展開",
    "【デッドスペース】アイザックが異世界でネクロモーフと戦う宇宙ホラー",
    "【零】深紅が異世界の呪いを射影機で祓う和風ホラー",
    "【サイコブレイク】セバスチャンが異世界の悪夢に挑む精神世界バトル",
    
    # ストラテジー系 vs 異世界
    "【指揮官】シドマイヤーの文明が異世界に - 現代兵器vs魔法軍の戦略シミュレーション",
    "【将軍】信長の野望の武将が異世界転生したら天下統一できる？",
    "【司令官】スタークラフトのテラン軍が異世界侵攻したら",
    "【提督】艦これ提督が異世界海戦を指揮したら無敵艦隊誕生",
    "【総統】HOI4プレイヤーが異世界で国家運営したら最強国家建設",
    
    # レーシング vs 異世界
    "【レーサー】頭文字Dの拓海が異世界カーレースに参戦 - ドリフトで魔法カート撃破",
    "【ドライバー】グランツーリスモのドライバーが異世界F1グランプリ制覇",
    "【ライダー】マリオカートのキャラが異世界レースに - アイテムで大混乱",
    "【パイロット】F-ZEROのキャプテン・ファルコンが異世界で伝説のレーサーに",
    "【走り屋】ニード・フォー・スピードの主人公が異世界ストリートレース制覇",
    
    # スポーツゲーム vs 異世界
    "【サッカー】ウイイレの選手が異世界サッカー大会で無双する方法",
    "【野球】パワプロの選手が異世界野球で魔球を投げる展開",
    "【バスケ】NBAプレイヤーが異世界バスケで身体能力チート発揮",
    "【テニス】パワースマッシュの選手が異世界テニストーナメント制覇",
    "【ゴルフ】みんゴルのキャラが異世界ゴルフで魔法ショット披露",
    
    # パズル・カジュアル vs 異世界
    "【落ちゲー】ぷよぷよのアルルが異世界で魔法パズルバトル最強説",
    "【テトリス】テトリミノが異世界建築に革命をもたらす件",
    "【音ゲー】太鼓の達人が異世界で音楽魔法を奏でたら",
    "【リズム】パラッパラッパーが異世界ラップバトルで伝説に",
    "【パズル】ポータルの主人公が異世界でポータルガン使ったらチート",
    
    # レトロゲーム vs 異世界
    "【8bit勇者】ロックマンが異世界に転送されたら特殊武器で無双",
    "【横スクロール】魂斗羅の兵士が異世界戦争に参戦したら一騎当千",
    "【アクション】忍者龍剣伝のリュウが異世界忍者として活躍",
    "【シューティング】グラディウスのビックバイパーが異世界空戦で無敵",
    "【ベルトスクロール】ファイナルファイトのハガーが異世界で市長兼最強戦士に",
]
"""

# 進捗管理ファイル
PROGRESS_FILE = "gaming_isekai_battle_batch_progress.json"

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
    logger.info("🎮 ゲームブログ - ゲームキャラ異世界対決 バッチ記事生成開始（テスト版）")
    logger.info("=" * 80)
    logger.info(f"総トピック数: {len(TOPICS)}件（テスト用）")
    logger.info(f"ブログタイプ: gaming")
    logger.info(f"プロバイダー: claude (sonnet-4.5)")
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
            logger.info(f"🌍 [{current}/{total}] 異世界対決記事生成中...")
            logger.info(f"対決: {topic}")
            logger.info(f"残り: {remaining}件")
            logger.info("=" * 80)
            
            try:
                # MultiSourceWordPressFlowを使用（GUIと同じフロー）
                flow = MultiSourceWordPressFlow(
                    provider="claude",
                    blog_type="gaming"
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
