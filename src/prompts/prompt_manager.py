#!/usr/bin/env python3
"""
プロンプトパターン管理システム

複数のプロンプトパターンを管理し、状況に応じて最適なパターンを選択する
"""

import os
import logging
from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class PromptPattern(Enum):
    """プロンプトパターンの種類"""
    STANDARD = "standard"           # 標準パターン（現在のデフォルト）
    PSYCHOLOGY = "psychology"       # 心理学・認知科学テクニック活用パターン
    DETAILED = "detailed"           # 詳細解説パターン
    CASUAL = "casual"               # カジュアル・親しみやすいパターン
    PROFESSIONAL = "professional"   # プロフェッショナル・フォーマルパターン
    STORYTELLING = "storytelling"   # ストーリーテリングパターン
    LISTICLE = "listicle"          # リスト形式パターン
    HOWTO = "howto"                # ハウツー・チュートリアルパターン
    COMPARISON = "comparison"       # 比較・レビューパターン


@dataclass
class PromptConfig:
    """プロンプト設定"""
    pattern: PromptPattern
    name: str
    description: str
    tone: str                      # 文体・トーン
    structure: str                 # 記事構成
    target_audience: str           # 対象読者
    word_count_min: int           # 最小文字数
    special_instructions: str      # 特別な指示


class PromptManager:
    """プロンプトパターン管理クラス"""
    
    def __init__(self, blog_type: str = "ai"):
        """
        初期化
        
        Args:
            blog_type: ブログタイプ ("ai", "gaming", "note", "rakuten_room", "premium")
        """
        self.blog_type = blog_type
        self.patterns: Dict[PromptPattern, PromptConfig] = {}
        self._initialize_patterns()
        
        logger.info(f"PromptManager初期化完了 (blog_type: {blog_type}, パターン数: {len(self.patterns)})")
    
    def _initialize_patterns(self):
        """プロンプトパターンを初期化"""
        
        # 標準パターン（現在のデフォルト）
        self.patterns[PromptPattern.STANDARD] = PromptConfig(
            pattern=PromptPattern.STANDARD,
            name="標準パターン",
            description="バランスの取れた標準的な記事スタイル",
            tone="フレンドリーで親しみやすい、専門用語は分かりやすく説明",
            structure="導入 → 概要 → 詳細 → メリット・デメリット → まとめ",
            target_audience="一般読者、最新トレンドに興味がある人",
            word_count_min=3000,
            special_instructions="正確性と読みやすさのバランスを重視"
        )
        
        # 心理学・認知科学テクニック活用パターン（第2パターン）
        self.patterns[PromptPattern.PSYCHOLOGY] = PromptConfig(
            pattern=PromptPattern.PSYCHOLOGY,
            name="心理学活用パターン",
            description="心理学・認知科学のテクニックで読者を引き込む",
            tone="自然で親しみやすいが、心理的トリガーを巧みに使用",
            structure="フック → 共感 → 好奇心喚起 → 価値提示 → 行動促進 → 満足感",
            target_audience="すべての読者（無意識レベルで引き込む）",
            word_count_min=3000,
            special_instructions="心理学・認知科学のテクニックを自然に織り込む"
        )
        
        # 詳細解説パターン
        self.patterns[PromptPattern.DETAILED] = PromptConfig(
            pattern=PromptPattern.DETAILED,
            name="詳細解説パターン",
            description="技術的な詳細まで踏み込んだ深い解説",
            tone="専門的だが分かりやすい、論理的で体系的",
            structure="背景 → 技術詳細 → 仕組み → 応用例 → 技術的考察 → まとめ",
            target_audience="技術に詳しい読者、深く理解したい人",
            word_count_min=4000,
            special_instructions="技術的な正確性を最優先、図解や具体例を豊富に使用"
        )
        
        # カジュアルパターン
        self.patterns[PromptPattern.CASUAL] = PromptConfig(
            pattern=PromptPattern.CASUAL,
            name="カジュアルパターン",
            description="親しみやすく軽快な語り口",
            tone="フランクで会話的、絵文字や口語表現を適度に使用",
            structure="つかみ → 本題 → 体験談 → おすすめポイント → まとめ",
            target_audience="気軽に読みたい人、初心者",
            word_count_min=2500,
            special_instructions="難しい説明は避け、具体例と体験談を重視"
        )
        
        # プロフェッショナルパターン
        self.patterns[PromptPattern.PROFESSIONAL] = PromptConfig(
            pattern=PromptPattern.PROFESSIONAL,
            name="プロフェッショナルパターン",
            description="ビジネス・企業向けのフォーマルな記事",
            tone="フォーマルで丁寧、客観的で信頼性重視",
            structure="エグゼクティブサマリー → 背景 → 分析 → 提言 → 結論",
            target_audience="ビジネスパーソン、意思決定者",
            word_count_min=3500,
            special_instructions="データと事実に基づく客観的な分析、ビジネス価値を明確に"
        )
        
        # ストーリーテリングパターン
        self.patterns[PromptPattern.STORYTELLING] = PromptConfig(
            pattern=PromptPattern.STORYTELLING,
            name="ストーリーテリングパターン",
            description="物語性のある引き込まれる記事",
            tone="ドラマチックで感情的、読者を引き込む",
            structure="導入（問題提起） → 展開（試行錯誤） → 転機 → 解決 → 教訓",
            target_audience="ストーリーを楽しみたい人、共感を求める人",
            word_count_min=3000,
            special_instructions="実体験や具体的なエピソードを中心に、感情の動きを描写"
        )
        
        # リスト形式パターン
        self.patterns[PromptPattern.LISTICLE] = PromptConfig(
            pattern=PromptPattern.LISTICLE,
            name="リスト形式パターン",
            description="「〇〇選」「〇〇のポイント」形式",
            tone="簡潔で分かりやすい、要点を明確に",
            structure="導入 → リスト項目1 → リスト項目2 → ... → まとめ",
            target_audience="要点を素早く知りたい人、比較検討したい人",
            word_count_min=2500,
            special_instructions="各項目を簡潔に、視覚的に分かりやすく構成"
        )
        
        # ハウツーパターン
        self.patterns[PromptPattern.HOWTO] = PromptConfig(
            pattern=PromptPattern.HOWTO,
            name="ハウツーパターン",
            description="実践的な手順を詳しく解説",
            tone="指導的で親切、ステップバイステップ",
            structure="準備 → 手順1 → 手順2 → ... → 確認 → トラブルシューティング → まとめ",
            target_audience="実際に試したい人、初心者",
            word_count_min=3000,
            special_instructions="具体的な手順を明確に、スクリーンショットや図解を想定"
        )
        
        # 比較・レビューパターン
        self.patterns[PromptPattern.COMPARISON] = PromptConfig(
            pattern=PromptPattern.COMPARISON,
            name="比較・レビューパターン",
            description="複数の選択肢を比較・評価",
            tone="客観的で公平、メリット・デメリットを明確に",
            structure="比較対象の紹介 → 比較軸の設定 → 詳細比較 → 総合評価 → 推奨",
            target_audience="購入・導入を検討している人、選択に迷っている人",
            word_count_min=3500,
            special_instructions="公平な比較、具体的な数値やスペック、使用シーン別の推奨"
        )
    
    def get_pattern(self, pattern: PromptPattern) -> PromptConfig:
        """
        指定されたパターンの設定を取得
        
        Args:
            pattern: プロンプトパターン
            
        Returns:
            プロンプト設定
        """
        if pattern not in self.patterns:
            logger.warning(f"パターン {pattern} が見つかりません。標準パターンを使用します。")
            return self.patterns[PromptPattern.STANDARD]
        
        return self.patterns[pattern]
    
    def list_patterns(self) -> List[PromptConfig]:
        """
        利用可能なパターン一覧を取得
        
        Returns:
            パターン設定のリスト
        """
        return list(self.patterns.values())
    
    def build_prompt(
        self,
        topic: str,
        pattern: PromptPattern = PromptPattern.STANDARD,
        context: str = "",
        custom_instructions: str = ""
    ) -> str:
        """
        指定されたパターンでプロンプトを構築
        
        Args:
            topic: 記事トピック
            pattern: プロンプトパターン
            context: 追加コンテキスト（参考情報など）
            custom_instructions: カスタム指示
            
        Returns:
            構築されたプロンプト
        """
        # 心理学パターンの場合は専用メソッドを使用
        if pattern == PromptPattern.PSYCHOLOGY:
            return self._build_psychology_prompt(topic, context, custom_instructions)
        
        config = self.get_pattern(pattern)
        
        # ブログタイプ別の基本指示
        blog_specific = self._get_blog_specific_instructions()
        
        # アフィリエイト指示（blog_typeに応じて）
        affiliate_instruction = self._get_affiliate_instructions()
        
        # コンテキストセクション
        context_section = f"\n\n【参考情報】\n{context}" if context else ""
        
        # カスタム指示セクション
        custom_section = f"\n\n【追加指示】\n{custom_instructions}" if custom_instructions else ""
        
        prompt = f"""
以下のトピックについて、「{config.name}」スタイルで高品質な記事を生成してください。

トピック: {topic}{context_section}

【記事スタイル】
パターン: {config.name}
説明: {config.description}

【文体とトーン】
{config.tone}

【記事の構成】
{config.structure}

【対象読者】
{config.target_audience}

【特別な指示】
{config.special_instructions}

{blog_specific}

【記事本文の要件】
- **文字数**: {config.word_count_min}文字以上
- **形式**: Markdown形式
- **開始**: 必ず「# [記事タイトル]」で開始
- **最新性**: 2025年10月時点の最新情報を含める
- **視覚的要素**: 読みやすさを重視し、適切な見出し構造と段落分けを行うこと

{affiliate_instruction}

【メタデータ要件】
1. **タイトル（title）**: 記事内容を正確に表す魅力的なタイトル（最大60文字）
2. **スラッグ（slug）**: SEO最適化されたURL用スラッグ（英数字とハイフン）
3. **メタディスクリプション（meta_description）**: 記事の要約（最大160文字）

【出力形式】
記事本文をMarkdown形式で出力してください。
タイトルは「# [タイトル]」の形式で記事の最初に含めてください。
{custom_section}

それでは、上記の要件に従って記事を生成してください。
"""
        
        return prompt
    
    def _build_psychology_prompt(
        self,
        topic: str,
        context: str = "",
        custom_instructions: str = ""
    ) -> str:
        """
        心理学・認知科学テクニックを活用したプロンプトを構築
        
        Args:
            topic: 記事トピック
            context: 追加コンテキスト
            custom_instructions: カスタム指示
            
        Returns:
            心理学テクニックを織り込んだプロンプト
        """
        # ブログタイプ別の心理学指示
        psychology_specific = self._get_psychology_instructions()
        
        # アフィリエイト指示
        affiliate_instruction = self._get_affiliate_instructions()
        
        # コンテキストセクション
        context_section = f"\n\n【参考情報】\n{context}" if context else ""
        
        # カスタム指示セクション
        custom_section = f"\n\n【追加指示】\n{custom_instructions}" if custom_instructions else ""
        
        prompt = f"""
以下のトピックについて、心理学・認知科学のテクニックを自然に活用した、読者を引き込む高品質な記事を生成してください。

トピック: {topic}{context_section}

{psychology_specific}

【記事構成の心理学的設計】

1. **フック（最初の3行）**
   - 具体的な問題シーンまたは驚きの事実で開始
   - 読者の「自分事」として認識させる
   - 「続きを読みたい」と思わせる好奇心ギャップを作る

2. **共感フェーズ**
   - 読者の悩みや課題を言語化
   - 「わかる！」と思わせる具体的な描写
   - 孤独感を解消する「あなただけじゃない」メッセージ

3. **好奇心喚起**
   - 「なぜ？」「どうやって？」の疑問を提示
   - 常識を覆す情報や意外な事実
   - 知的好奇心を刺激する問いかけ

4. **価値提示（メインコンテンツ）**
   - 具体的で実践可能な情報
   - ストーリーや事例で理解を深める
   - 視覚的にわかりやすい構成（見出し、箇条書き）

5. **行動促進**
   - 「今すぐできる」小さな一歩を提示
   - 行動障壁を下げる具体的な手順
   - ポジティブな未来像を描く

6. **満足感と継続**
   - 記事の価値を再確認
   - 読者の成長や変化を予感させる
   - 次のステップへの自然な誘導

【文章テクニック】

📝 **リズムと読みやすさ**
- 短文・長文・短文のリズムで飽きさせない
- 1段落は3-4行以内（スマホでの読みやすさ）
- 適度な余白と改行で視覚的な快適さ

🎯 **注意の維持**
- 見出しに数字や具体性（「3つの理由」「5分で理解」）
- 小見出しで定期的に新鮮さを提供
- 重要ポイントは太字や箇条書きで強調

💬 **対話的な語り口**
- 「あなたは〜していませんか？」で問いかけ
- 「実は...」「意外にも...」で会話的に
- 「〜ですよね」で共感を示す

🧩 **認知的流暢性**
- 難しい概念は日常的な比喩で説明
- 専門用語の後に必ず平易な言い換え
- 「つまり」「要するに」で定期的に要約

【心理的トリガーの自然な活用】

✅ **使用すべきテクニック**
- 社会的証明（「多くの人が」「業界標準」）
- 権威性（「専門家によると」「研究結果では」）
- 希少性（「今だけ」「限定的に」）※自然な範囲で
- 一貫性（記事全体で一つのメッセージ）
- 好意（共感、親近感、自己開示）

❌ **避けるべき過度な煽り**
- 誇張表現（「絶対」「100%」「誰でも」）
- 不安を過度に煽る表現
- 根拠のない断定
- 押し付けがましい表現

【記事本文の要件】
- **文字数**: 3000文字以上
- **形式**: Markdown形式
- **開始**: 必ず「# [記事タイトル]」で開始
- **最新性**: 2025年10月時点の最新情報を含める
- **自然さ**: テクニックは自然に、読者に気づかれないレベルで

{affiliate_instruction}

【メタデータ要件】
1. **タイトル（title）**: 好奇心を刺激する魅力的なタイトル（最大60文字）
   - 数字や具体性を含める
   - ベネフィットを明確に
   - 「なぜ？」「どうやって？」などの疑問形も効果的

2. **スラッグ（slug）**: SEO最適化されたURL用スラッグ（英数字とハイフン）

3. **メタディスクリプション（meta_description）**: クリックを促す説明（最大160文字）
   - 記事の価値を明確に
   - 好奇心ギャップを作る
{custom_section}

【最重要】
心理学テクニックは「自然に」「読者に気づかれないレベルで」活用してください。
押し付けがましさや不自然さは逆効果です。読者が「面白い」「役に立つ」と感じる記事を目指してください。

それでは、上記の要件に従って、読者を引き込む魅力的な記事を生成してください。
"""
        
        return prompt
    
    def _get_blog_specific_instructions(self) -> str:
        """ブログタイプ別の特別な指示を取得"""
        instructions = {
            "ai": """
【AIブログ特有の指示】
- 最新のAI技術トレンドを反映
- 技術的な正確性を保ちつつ、一般読者にも分かりやすく
- 実用的な活用例を豊富に含める
- 倫理的な側面にも配慮
""",
            "gaming": """
【ゲーミングブログ特有の指示】
- ゲーマー目線での実用的な情報
- スペックや性能を具体的に
- コストパフォーマンスの観点を含める
- 実際のゲームプレイでの体験を想定
""",
            "note": """
【note特有の指示】
- クリーンで読みやすい文章
- アフィリエイトリンクは含めない
- 純粋なコンテンツの価値を重視
- 読者との対話を意識した語り口
""",
            "premium": """
【有料コンテンツ特有の指示】
- 他では得られない独自の価値を提供
- 実践的で即座に活用できる情報
- 具体的な数値やデータを豊富に
- 読者が「お金を払って良かった」と思える品質
""",
            "rakuten_room": """
【楽天ルーム特有の指示】
- 商品の魅力を具体的に伝える
- 使用シーンを明確にイメージさせる
- 購入の決め手となる情報を提供
- 親しみやすく、購買意欲を高める表現
"""
        }
        
        return instructions.get(self.blog_type, instructions["ai"])
    
    def _get_psychology_instructions(self) -> str:
        """心理学パターン用のブログタイプ別指示を取得"""
        psychology_instructions = {
            "ai": """
【AIブログ × 心理学テクニック】

🧠 **認知バイアスの活用**
- **新近性効果**: 「2025年10月、ついに〜」で最新性を強調
- **権威性バイアス**: 「OpenAI発表」「Google研究チームによると」で信頼性向上
- **社会的証明**: 「すでに100万人が利用」「業界標準になりつつある」
- **希少性**: 「今だけ」「限定的に」で緊急性を演出

📖 **ストーリーテリング**
- 冒頭で具体的な問題シーンを描写（「締め切りに追われて...」）
- 読者が自分事として捉えられる状況設定
- Before/Afterを明確に対比

🎯 **注意の獲得と維持**
- 最初の3行で強烈なフックを設置
- 見出しに数字や具体性を入れる（「3つの理由」「5分で理解」）
- 段落は3-4行以内で改行し、視覚的な疲労を軽減

💡 **好奇心ギャップ理論**
- 「知っているつもりだけど実は...」で認知的不協和を作る
- 「意外な事実」「驚きの結果」で興味を引く
- 質問形式の見出しで読者の思考を刺激

🔄 **認知的流暢性**
- 難しい概念は日常的な比喩で説明
- 「つまり」「要するに」で定期的に要約
- 専門用語の後に必ず平易な言い換えを添える
""",
            "gaming": """
【ゲーミングブログ × 心理学テクニック】

🎮 **ゲーマー心理の理解**
- **達成欲求**: 「勝率が上がる」「ランクが上がる」など具体的な成果を提示
- **競争心**: 「プロも使っている」「上位ランカーの選択」で優越感を刺激
- **所属欲求**: 「みんなが使っている」「コミュニティで話題」で仲間意識

⚡ **即時性と具体性**
- 冒頭で「FPS+30向上」「遅延-5ms」など数値で衝撃を与える
- 「今すぐできる」「設定変更だけで」で行動障壁を下げる
- ビフォーアフターの対比を鮮明に

🏆 **損失回避バイアス**
- 「知らないと損する」「これを使わないのはもったいない」
- 「ライバルに差をつけられる前に」で危機感を煽る
- 「無料でできる」「追加コストなし」で心理的障壁を除去

🎯 **具体的イメージ喚起**
- 「Apex Legendsで」「Valorantの競技シーンで」など具体的なゲーム名
- 「クラッチシーンで」「1vs1の場面で」など臨場感のある状況描写
- 読者が自分のプレイシーンを想像できる表現

🔥 **感情的トリガー**
- 「悔しい思いをした経験」から共感を得る
- 「あの瞬間の興奮」でポジティブな感情を喚起
- 「ストレスフリーなプレイ」で理想の状態を提示
""",
            "note": """
【note × 心理学テクニック】

✨ **共感と信頼の構築**
- **自己開示**: 冒頭で自分の失敗や悩みを率直に語る
- **脆弱性の提示**: 完璧ではない自分を見せることで親近感
- **共通の敵**: 「私も同じ悩みを抱えていました」で連帯感

📚 **知的好奇心の刺激**
- 「なぜ〜なのか？」で疑問を投げかける
- 「実は...」「意外にも...」で予想を裏切る
- 「〜の真実」「〜の本質」で深い洞察を約束

🌊 **読みやすさの心理学**
- 冒頭は短い文で勢いをつける
- リズムを意識した文章構成（短・長・短のパターン）
- 適度な余白と改行で視覚的な快適さ

💭 **内省を促す問いかけ**
- 「あなたは〜していませんか？」で自己認識を促す
- 「もし〜だったら？」で想像力を刺激
- 「本当に大切なのは...」で価値観に訴える

🎁 **価値の段階的提示**
- 最初に小さな価値を提供（無料部分で満足感）
- 徐々に深い洞察へ導く（有料部分への自然な流れ）
- 最後に「次のステップ」を示して継続的な関係を構築

🔗 **認知的一貫性**
- 記事全体で一つのメッセージを貫く
- 矛盾のない論理展開で信頼性を高める
- 結論で冒頭の問いに明確に答える
"""
        }
        
        return psychology_instructions.get(self.blog_type, psychology_instructions["ai"])
    
    def _get_affiliate_instructions(self) -> str:
        """アフィリエイト指示を取得"""
        # note、premium、rakuten_roomではアフィリエイト指示を含めない
        if self.blog_type in ["note", "premium"]:
            return ""
        
        amazon_tag = os.getenv("AMAZON_PARTNER_TAG", "")
        if not amazon_tag:
            return ""
        
        return f"""
【アフィリエイトリンク】
具体的な商品名を言及する際は、Markdownリンク形式で記載してください：
[商品名](https://www.amazon.co.jp/s?k=商品名&tag={amazon_tag})

注意: 一般的なカテゴリー名にはリンクを付けないでください。
"""


if __name__ == "__main__":
    # テスト実行
    manager = PromptManager(blog_type="ai")
    
    print("=" * 60)
    print("利用可能なプロンプトパターン")
    print("=" * 60)
    
    for config in manager.list_patterns():
        print(f"\n【{config.name}】")
        print(f"説明: {config.description}")
        print(f"トーン: {config.tone}")
        print(f"構成: {config.structure}")
        print(f"対象: {config.target_audience}")
        print(f"最小文字数: {config.word_count_min}")
    
    print("\n" + "=" * 60)
    print("サンプルプロンプト生成")
    print("=" * 60)
    
    test_topic = "ChatGPTの最新機能と活用法"
    prompt = manager.build_prompt(
        topic=test_topic,
        pattern=PromptPattern.HOWTO,
        context="2025年10月時点でChatGPTには音声会話機能が追加されています"
    )
    
    print(f"\nトピック: {test_topic}")
    print(f"パターン: ハウツー")
    print(f"\n生成されたプロンプト:\n{prompt[:500]}...")
