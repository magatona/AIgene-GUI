#!/usr/bin/env python3
"""
ゲームブログ向けバッチ記事生成スクリプト - ポケモンVS他作品クロスオーバー特集

使用方法:
    python run_pokemon_crossover_batch.py
    
機能:
- 30個のポケモンVS他作品トピックを順番に記事生成
- Gemini 3 Pro Preview使用
- 画像生成、アフィリエイト、Google検索すべて有効
- アイキャッチ画像自動設定
- 途中で止めても、次回は続きから再開可能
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
        logging.FileHandler('pokemon_crossover_batch.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ポケモンVS他作品クロスオーバートピック30選
TOPICS = [
    # 神話級・最強決戦
    "【創造神対決】アルセウス VS 大神アマテラス - 世界を創り変える力を持つ二柱の神威のぶつかり合い",
    "【科学が生んだ悲劇】ミュウツー VS セフィロス - 遺伝子操作とジェノバ細胞、存在意義をかけた哲学的バトル",
    "【反骨の神】ギラティナ VS クレイトス - 破れた世界での物理法則無視の激闘",
    "【厄災の竜王】ムゲンダイナ VS バハムート - 惑星を滅ぼすエネルギー量を持つドラゴン同士の空中戦",
    "【光を喰らう者】ネクロズマ VS カービィ - 無限の食欲とエネルギー吸収のパラドックス対決",
    
    # トレーナー・召喚士対決
    "【沈黙の最強】レッド VS ジョーカー - 6匹の構築とペルソナチェンジの戦術的読み合い",
    "【チャンピオン対決】シロナ VS クラウド - ガブリアスとバスターソード、相棒との絆で戦う者たち",
    "【組織のボス】サカキ VS アルバート・ウェスカー - ポケモンという生体兵器とウイルスの応用",
    "【数式と心】N（エヌ）VS 9S - 真実を知りすぎた彼らが戦場で交わす悲しくも優しい対話",
    "【無敗のチャンピオン】ダンデ VS マリオ - エンターテイナーとしての頂上決戦",
    
    # 剣士・武道家・忍者
    "【礼節の剣】エルレイド VS リンク - サイコカッターとマスターソード、達人の一瞬の戦い",
    "【波動使い】ルカリオ VS リュウ - 波動対波動拳、己の肉体と精神を極限まで高めた者同士の拳の語らい",
    "【変幻自在の忍】ゲッコウガ VS 隻狼 - 水手裏剣と忍義手、影に生きる者たちの超高速ステルスバトル",
    "【聖剣の騎士】ザシアン VS アルトリア・ペンドラゴン - 妖精王の剣と約束された勝利の剣、騎士道精神溢れる正々堂々勝負",
    "【料理人バトル】カモネギ（ガラル）VS 団子屋の主人 - 長ネギという名の剣と巨大な串、食材への感謝を込めた戦い",
    
    # 異能・特殊能力
    "【影の恐怖】ゲンガー VS キングテレサ - どちらが先に相手を異次元へ引きずり込むか、ホラーな知恵比べ",
    "【変身対合体】メタモン VS スライム - 増殖、変身、物理耐性、軟体生物の頂点捕食",
    "【IQ5000の予知】フーディン VS サンズ - 未来予知とパターン認識、第四の壁を超えたメタ認知バトル",
    "【悪夢の支配者】ダークライ VS フレディ - 夢の世界での支配権を巡る、眠ったら終わりのサバイバル",
    "【イリュージョン対決】ゾロアーク VS スネーク - 騙し合い、化かし合い、戦場における情報の欺瞞戦",
    
    # スピード・メカ・科学
    "【未来の加速】ミライドン VS ソニック - 電光石火のレースバトル、摩擦熱で大地が焦げる",
    "【機械の心】テツノブジン VS 2B - 感情を持たないはずの機械たちが戦いの中で見せる心の火花",
    "【電脳空間】ポリゴンZ VS ロックマンエグゼ - バグったプログラム対ネットナビ、データ書き換え合戦",
    "【大陸を動かす巨人】レジギガス VS ワンダの巨像 - スローモーだが一撃が地割れを起こす怪獣映画級バトル",
    "【ステルス戦闘機】ドラパルト VS アーウィン - マッハで飛び交うドラメシヤとレーザーのドッグファイト",
    
    # マスコット・癒やし？
    "【国民的対決】ピカチュウ VS ジバニャン - 10万ボルトとひゃくれつ肉球、子供たちの夢を守るプライド激突",
    "【進化の可能性】イーブイ VS チョッパー - 可愛さの中に秘めた、仲間を守るための怪物への変貌",
    "【中身を見てはいけない】ミミッキュ VS ホロウナイト - 布の下の闇と仮面の下の空虚、ゴシックで切ないダークファンタジー",
    "【不動の食欲】カビゴン VS デデデ大王 - ハンマーとヘビーボンバー、お腹の弾力性が勝負を決める",
    "【最弱対決】コイキング VS スペランカー - はねるだけで死にかけるか段差で死ぬか、ある意味一番ハラハラする戦い",
]

# 進捗管理ファイル
PROGRESS_FILE = "pokemon_crossover_batch_progress.json"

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
    # タイトルに【IF考察】を追加
    os.environ['ENABLE_IF_TITLE_PREFIX'] = 'true'
    
    # 途中アフィリエイトを無効化
    os.environ['ENABLE_MID_ARTICLE_AFFILIATE'] = 'false'
    
    logger.info("=" * 80)
    logger.info("🎮 ゲームブログ - ポケモンVS他作品クロスオーバー バッチ記事生成開始")
    logger.info("=" * 80)
    logger.info(f"総トピック数: {len(TOPICS)}件")
    logger.info(f"ブログタイプ: gaming")
    logger.info(f"プロバイダー: gemini (Gemini 3 Pro Preview)")
    logger.info(f"画像生成: 有効（高品質モード）")
    logger.info(f"途中アフィリエイト: 無効")
    logger.info(f"末尾アフィリエイト: 有効")
    logger.info(f"Google検索: 有効")
    logger.info(f"アイキャッチ画像: 自動設定")
    logger.info(f"タイトルプレフィックス: 【IF考察】")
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
            logger.info(f"⚔️ [{current}/{total}] ポケモンクロスオーバー記事生成中...")
            logger.info(f"対決: {topic}")
            logger.info(f"残り: {remaining}件")
            logger.info("=" * 80)
            
            try:
                # MultiSourceWordPressFlowを使用（GUIと同じフロー）
                flow = MultiSourceWordPressFlow(
                    provider="gemini",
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
