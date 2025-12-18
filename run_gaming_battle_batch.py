#!/usr/bin/env python3
"""
ゲームブログ向けバッチ記事生成スクリプト - 異能力バトルif対決特集

使用方法:
    python run_gaming_battle_batch.py
    
機能:
- 50個の異能力バトル対決トピックを順番に記事生成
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
        logging.FileHandler('gaming_battle_batch.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 異能力バトルif対決トピック50選
TOPICS = [
    # 時間操作系バトル
    "【時間停止対決】DIO vs ホムラ（まどマギ）- ザ・ワールドと時間停止魔法、どっちが最強？",
    "【時間跳躍】衛宮切嗣 vs 岡部倫太郎 - 固有時制御と世界線移動、タイムトラベラー頂上決戦",
    "【タイムループ】エルメロイ二世 vs ドクター・ストレンジ - 魔術師の時間操作バトル",
    "【時を操る者】トキ（北斗の拳）vs バイツァ・ダスト吉良 - 拳法vs時間逆行爆弾",
    
    # 精神・幻術系バトル
    "【頭脳戦の極み】夜神月 vs ルルーシュ - デスノートvsギアス、天才対決",
    "【最強幻術】イタチ vs 藍染 - 月読vs鏡花水月、幻術使い頂上決戦",
    "【最強教師】殺せんせー vs オールマイト - 教育者としての戦い",
    "【天才心理戦】レクター博士 vs 夜神月 - 心理学vs推理力",
    "【テレパシー】チャールズ・エグゼビア vs サトリ - 心を読む者同士の戦い",
    
    # 電撃・雷系バトル
    "【レールガン対決】御坂美琴 vs ピカチュウ - 超電磁砲vs10まんボルト",
    "【雷の使い手】善逸 vs キルア - 雷の呼吸vs電気変化系念能力",
    "【雷神対決】エネル vs ラクサス - ゴロゴロの実vs雷の滅竜魔法",
    "【最速雷使い】雷影 vs ソー - 忍者の雷遁vs神の雷",
    
    # 炎系バトル
    "【炎の兄弟対決】エース vs 煉獄杏寿郎 - メラメラの実vs炎の呼吸",
    "【焔の錬金術】ロイ・マスタング vs 煉獄杏寿郎 - 錬金術師vs剣士",
    "【黒い炎】サスケ（天照）vs 紅蓮 - アマテラスvs輻射波動",
    "【炎の竜】ナツ vs ヒノカミ炭治郎 - 滅竜魔法vs日の呼吸",
    
    # 氷・冷気系バトル
    "【氷の女王】エルサ vs 青キジ - アナ雪の魔法vs海軍大将のヒエヒエの実",
    "【氷の剣士】日番谷冬獅郎 vs グレイ - 氷輪丸vs氷の造形魔法",
    "【冷気使い】雪女 vs サブゼロ - 妖怪vs格闘家",
    
    # 空間操作系バトル
    "【最強候補対決】五条悟 vs アクセラレータ - 無下限術式vsベクトル操作",
    "【神威対決】オビト vs 黒霧（ヒロアカ）- カムイvs転送ワープ",
    "【瞬間移動】ミナト vs ナイトクローラー - 飛雷神vsテレポート",
    "【重力操作】ブラックホール能力者 vs 藤虎 - 重力の究極対決",
    
    # 超パワー・怪力系バトル
    "【最強議論】サイタマ vs 孫悟空 - ワンパンマンvsサイヤ人、永遠のテーマ",
    "【平和の象徴】オールマイト vs スーパーマン - ヒーローの頂点対決",
    "【理性なき破壊】ブロリー vs ハルク - 暴走パワー対決",
    "【地上最強】範馬勇次郎 vs キング・ブラッドレイ - 生物vs最強の眼",
    
    # 剣術・刀系バトル
    "【剣豪対決】ゾロ vs 緋村剣心 - 三刀流vs飛天御剣流",
    "【黒の剣士】キリト vs ガッツ - 二刀流vs大剣使い",
    "【最強の剣】セイバー vs リヴァイ兵長 - 聖剣vs人類最強",
    "【武蔵対決】宮本武蔵（Fate）vs 宮本武蔵（バガボンド）- 型月版vs井上版",
    
    # 吸血鬼・不死系バトル
    "【吸血鬼王】アーカード vs DIO - ヘルシングvsジョジョ",
    "【不死の王】鬼舞辻無惨 vs メリオダス - 鬼の始祖vs魔神族",
    "【ダンピール】吸血鬼ハンターD vs ブレイド - 半吸血鬼対決",
    
    # 再生・治癒系バトル
    "【不死身対決】デッドプール vs 禪院真希 - おしゃべり不死身vs天与呪縛",
    "【再生能力】ウルヴァリン vs ゴジラ細胞保有者 - アダマンチウムvs怪獣細胞",
    "【不死身の戦士】聖闘士 vs 不死身の杉元 - 聖衣vs金カム",
    
    # 変身・擬態系バトル
    "【変身能力】ミスティーク vs 物間寧人 - X-MENの変身vsコピー個性",
    "【コピー忍者】カカシ vs 黒死牟 - 写輪眼vs月の呼吸",
    "【天才科学者】桐生戦兎 vs トニー・スターク - 仮面ライダーvsアイアンマン",
    
    # 自然操作系バトル
    "【重力vs磁力】藤虎 vs マグニートー - 盲目の剣士vs磁界王",
    "【砂使い】我愛羅 vs クロコダイル - 砂操作能力者対決",
    "【地震能力】白ひげ vs マグニチュード - グラグラの実vs地震系最強",
    
    # 特殊能力系バトル
    "【時間加速vs真実】プッチ神父 vs GERジョルノ - メイドインヘブンvsゴールドエクスペリエンスレクイエム",
    "【覇気の頂点】シャンクス vs ミホーク - 四皇vs世界最強の剣士",
    "【ジョースター対決】承太郎 vs ジョナサン - 時止めスタプラvs波紋最強",
    
    # ゲームシステム系バトル
    "【ゲーマー最強】キリト vs 空白（ノゲノラ）- SAOの英雄vs無敗の兄妹",
    "【転生者対決】リムル vs モモンガ - 転生スライムvs骨王様",
    "【レベルアップ】ベル・クラネル vs 水篠颯太 - ダンまちvsゲーマーズ",
]

# 進捗管理ファイル
PROGRESS_FILE = "gaming_battle_batch_progress.json"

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
    logger.info("🎮 ゲームブログ - 異能力バトルif対決 バッチ記事生成開始")
    logger.info("=" * 80)
    logger.info(f"総トピック数: {len(TOPICS)}件")
    logger.info(f"ブログタイプ: gaming")
    logger.info(f"プロバイダー: gemini (最新モデル)")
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
            logger.info(f"⚔️ [{current}/{total}] 異能力バトル記事生成中...")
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
