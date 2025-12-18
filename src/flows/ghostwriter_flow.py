#!/usr/bin/env python3
"""
ゴーストライターフロー

あなたの思考・ブレインストーミング・メモから記事を生成する
パーソナルなゴーストライターシステム

特徴:
- 自由形式のメモ・思考を構造化された記事に変換
- あなたの文体・トーンを学習して再現
- 断片的なアイデアを完全な記事に昇華
- 既存フローとは完全に独立
"""

import os
import logging
from datetime import datetime
from typing import Dict, Any, Optional
from pathlib import Path

logger = logging.getLogger(__name__)


class GhostwriterFlow:
    """ゴーストライターフロー - あなたの思考から記事を生成"""
    
    def __init__(self, provider: str = "gemini"):
        """
        Args:
            provider: AIプロバイダー (gemini/claude4)
        """
        self.provider = provider
        self.last_article_result = None
        
        # プロバイダー初期化
        if provider == "gemini":
            from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
            self.generator = GeminiArticleGenerator(blog_type="note")
        elif provider in ("claude4", "claude", "claude-sonnet-4-5-20250929"):
            from src.generators.claude.claude4_article_generator import Claude4ArticleGenerator
            # Claude 4.5の場合は明示的にモデルを指定
            if provider == "claude-sonnet-4-5-20250929":
                self.generator = Claude4ArticleGenerator(blog_type="note", model="claude-sonnet-4-5-20250929")
            else:
                self.generator = Claude4ArticleGenerator(blog_type="note")
        else:
            logger.warning(f"未対応のプロバイダー: {provider}、Geminiにフォールバック")
            from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
            self.generator = GeminiArticleGenerator(blog_type="note")
        
        logger.info(f"ゴーストライターフロー初期化完了 (プロバイダー: {provider})")
    
    def generate_from_brainstorm(
        self,
        brainstorm_text: str,
        writing_style: str = "カジュアル",
        target_audience: str = "一般読者",
        article_length: str = "標準（2000-3000文字）",
        tone: str = "親しみやすい",
        additional_context: str = "",
        prompt_preset: str = "note風（自己啓発）"
    ) -> Dict[str, Any]:
        """
        ブレインストーミング・思考メモから記事を生成
        
        Args:
            brainstorm_text: あなたの思考・メモ・ブレインストーミング
            writing_style: 文体（カジュアル/フォーマル/専門的/ストーリー調）
            target_audience: ターゲット読者（一般読者/専門家/初心者/ビジネスパーソン）
            article_length: 記事の長さ（短め/標準/長め）
            tone: トーン（親しみやすい/真面目/情熱的/冷静）
            additional_context: 追加コンテキスト（任意）
            prompt_preset: プロンプトプリセット
        
        Returns:
            生成結果の辞書
        """
        try:
            logger.info("🎨 ゴーストライター記事生成開始...")
            logger.info(f"   文体: {writing_style}")
            logger.info(f"   ターゲット: {target_audience}")
            logger.info(f"   長さ: {article_length}")
            logger.info(f"   トーン: {tone}")
            
            # ブレインストーミングを分析
            analysis = self._analyze_brainstorm(brainstorm_text)
            logger.info(f"✅ ブレインストーミング分析完了")
            logger.info(f"   検出されたテーマ: {analysis['main_theme']}")
            logger.info(f"   キーポイント数: {len(analysis['key_points'])}")
            
            # ゴーストライター用プロンプトを構築
            prompt = self._build_ghostwriter_prompt(
                brainstorm_text=brainstorm_text,
                analysis=analysis,
                writing_style=writing_style,
                target_audience=target_audience,
                article_length=article_length,
                tone=tone,
                additional_context=additional_context,
                prompt_preset=prompt_preset
            )
            
            # 記事生成
            logger.info("📝 記事生成中...")
            result = self.generator.generate_article(prompt)
            
            if not result.success:
                logger.error(f"記事生成失敗: {result.error}")
                return {
                    'success': False,
                    'error': result.error
                }
            
            # 結果を保存
            self.last_article_result = {
                'title': result.title,
                'content': result.content,
                'success': True,
                'brainstorm_analysis': analysis,
                'settings': {
                    'writing_style': writing_style,
                    'target_audience': target_audience,
                    'article_length': article_length,
                    'tone': tone
                }
            }
            
            logger.info(f"✅ ゴーストライター記事生成完了: {result.title}")
            
            return self.last_article_result
            
        except Exception as e:
            logger.error(f"ゴーストライター記事生成エラー: {e}", exc_info=True)
            return {
                'success': False,
                'error': str(e)
            }
    
    def _analyze_brainstorm(self, brainstorm_text: str) -> Dict[str, Any]:
        """
        ブレインストーミングテキストを分析
        
        Args:
            brainstorm_text: ブレインストーミングテキスト
        
        Returns:
            分析結果
        """
        try:
            # Gemini APIで分析
            import google.generativeai as genai
            genai.configure(api_key=os.getenv('GEMINI_API_KEY'))
            model = genai.GenerativeModel('gemini-2.0-flash-exp')
            
            analysis_prompt = f"""
以下のブレインストーミング・思考メモを分析してください。

【ブレインストーミング】
{brainstorm_text}

【分析項目】
1. メインテーマ（一言で）
2. キーポイント（3-5個）
3. 感情・トーン（著者の感情や意図）
4. 想定される記事タイトル候補（3つ）
5. 記事の方向性（どんな記事にすべきか）

出力形式（必ずこの形式で）:
メインテーマ: [テーマ]
キーポイント: [ポイント1], [ポイント2], [ポイント3]
感情・トーン: [感情]
タイトル候補1: [タイトル1]
タイトル候補2: [タイトル2]
タイトル候補3: [タイトル3]
記事の方向性: [方向性]
"""
            
            response = model.generate_content(analysis_prompt)
            
            if response and response.text:
                # レスポンスをパース
                lines = response.text.strip().split('\n')
                analysis = {
                    'main_theme': '',
                    'key_points': [],
                    'emotion_tone': '',
                    'title_candidates': [],
                    'direction': ''
                }
                
                for line in lines:
                    if line.startswith('メインテーマ:'):
                        analysis['main_theme'] = line.split(':', 1)[1].strip()
                    elif line.startswith('キーポイント:'):
                        points = line.split(':', 1)[1].strip()
                        analysis['key_points'] = [p.strip() for p in points.split(',')]
                    elif line.startswith('感情・トーン:'):
                        analysis['emotion_tone'] = line.split(':', 1)[1].strip()
                    elif line.startswith('タイトル候補'):
                        title = line.split(':', 1)[1].strip()
                        analysis['title_candidates'].append(title)
                    elif line.startswith('記事の方向性:'):
                        analysis['direction'] = line.split(':', 1)[1].strip()
                
                return analysis
            
        except Exception as e:
            logger.warning(f"ブレインストーミング分析エラー: {e}")
        
        # フォールバック
        return {
            'main_theme': 'ブレインストーミングから抽出',
            'key_points': ['ポイント1', 'ポイント2', 'ポイント3'],
            'emotion_tone': '情熱的',
            'title_candidates': ['記事タイトル候補1', '記事タイトル候補2', '記事タイトル候補3'],
            'direction': '読者に価値を提供する実用的な記事'
        }
    
    def _build_ghostwriter_prompt(
        self,
        brainstorm_text: str,
        analysis: Dict[str, Any],
        writing_style: str,
        target_audience: str,
        article_length: str,
        tone: str,
        additional_context: str,
        prompt_preset: str = "note風（自己啓発）"
    ) -> str:
        """
        ゴーストライター用プロンプトを構築
        
        Args:
            brainstorm_text: ブレインストーミングテキスト
            analysis: 分析結果
            writing_style: 文体
            target_audience: ターゲット読者
            article_length: 記事の長さ
            tone: トーン
            additional_context: 追加コンテキスト
            prompt_preset: プロンプトプリセット
        
        Returns:
            プロンプト
        """
        # 文字数の目安
        length_guide = {
            "短め（1000-1500文字）": "1000-1500文字",
            "標準（2000-3000文字）": "2000-3000文字",
            "長め（3000-5000文字）": "3000-5000文字"
        }
        target_length = length_guide.get(article_length, "2000-3000文字")
        
        prompt = f"""
あなたは優秀なゴーストライターです。以下のブレインストーミング・思考メモから、完成度の高い記事を作成してください。

【著者のブレインストーミング・思考メモ】
{brainstorm_text}

【分析結果】
- メインテーマ: {analysis['main_theme']}
- キーポイント: {', '.join(analysis['key_points'])}
- 感情・トーン: {analysis['emotion_tone']}
- 記事の方向性: {analysis['direction']}

【記事作成の指示】
- 文体: {writing_style}
- ターゲット読者: {target_audience}
- 記事の長さ: {target_length}
- トーン: {tone}
"""
        
        if additional_context:
            prompt += f"\n【追加コンテキスト】\n{additional_context}\n"
        
        prompt += """
【重要な要件】
1. 著者の思考・意図を正確に汲み取り、それを読者に伝わりやすい形に昇華してください
2. 断片的なアイデアを論理的に構造化し、説得力のある記事にしてください
3. 著者の個性・声（ボイス）を記事に反映させてください
4. 読者にとって価値のある、実用的な内容にしてください
5. 自然で読みやすい文章を心がけてください
"""
        
        # プリセットに応じたスタイルガイドを追加
        prompt += self._get_preset_style_guide(prompt_preset)
        
        return prompt
    
    def _get_preset_style_guide(self, preset: str) -> str:
        """プリセットに応じたスタイルガイドを取得"""
        
        if preset == "note風（自己啓発）":
            return """

【note風・自己啓発スタイルの執筆ガイドライン】

✨ 文体の特徴：
- 「です・ます」調で親しみやすく
- 読者に直接語りかけるような口調
- 「〜だと思うんです」「〜なんですよね」など、柔らかい表現
- 一人称は「私」または「僕」を使用
- 改行を多めに使い、読みやすさを重視
- 絵文字は控えめに（タイトルや見出しのみ）

📝 構成の特徴：
- 冒頭で自分の体験や気づきから入る
- 「最近、こんなことを考えていました」のような語り出し
- 見出しは質問形式や共感を誘う形に
- 具体的なエピソードや数字を入れる
- 読者への問いかけを随所に入れる
- 最後は前向きなメッセージで締める

💭 トーンの特徴：
- 上から目線ではなく、同じ目線で語る
- 「正解を教える」ではなく「一緒に考える」スタンス
- 失敗談や弱みも素直に見せる
- 「〜かもしれません」「〜だと感じています」など、断定を避ける
- 読者の悩みに寄り添う共感的な姿勢

【記事構成】
1. 導入（個人的な体験・気づき）
   例：「最近、〜について考えることが増えました」
   
2. 問題提起（読者の共感を得る）
   例：「こんな経験、ありませんか？」
   
3. 本文（体験談と学び）
   - 具体的なエピソード
   - そこから得た気づき
   - 読者への問いかけ
   
4. まとめ（前向きなメッセージ）
   例：「一緒に、少しずつ前に進んでいきましょう」

【避けるべき表現】
❌ 「〜すべきです」「〜しなければなりません」（命令的）
❌ 「〜が正しい」「〜が間違っている」（断定的）
❌ 専門用語の羅列（難しい言葉は避ける）
❌ 箇条書きの多用（語りかける文章を重視）
❌ 「はじめに」「まとめ」などの堅い見出し

【推奨する表現】
✅ 「〜してみるのはどうでしょう」（提案的）
✅ 「私はこう思うんです」（個人的な意見）
✅ 「あなたはどう感じますか？」（問いかけ）
✅ 「一緒に考えてみませんか」（共感的）
✅ 具体的な数字や体験談（リアリティ）

それでは、著者の思考を、note風の温かく語りかけるような記事に変換してください。
読者の心に寄り添い、共感を呼ぶ文章を目指してください。
"""
        
        elif preset == "だ・である調":
            return """

【だ・である調スタイルの執筆ガイドライン】

✨ 文体の特徴：
- 「だ・である」調で断定的に
- 論文や評論のような格調高い文体
- 客観的で冷静な視点
- 一人称は「筆者」または省略
- 改行は控えめ、段落を重視

📝 構成の特徴：
- 序論・本論・結論の三部構成
- 論理的な展開を重視
- データや事実を基に論じる
- 見出しは簡潔で明確に
- 主張と根拠を明確に示す

💭 トーンの特徴：
- 客観的で分析的
- 感情表現は控えめ
- 「〜である」「〜だ」で断定
- 「〜と考えられる」「〜と言えよう」
- 学術的・知的な印象

それでは、著者の思考を、格調高い論評記事に変換してください。
"""
        
        elif preset == "風刺・皮肉系":
            return """

【風刺・皮肉系スタイルの執筆ガイドライン】

✨ 文体の特徴：
- 皮肉やユーモアを効かせた表現
- 「〜らしい」「〜とのことだ」など、距離を置いた表現
- 社会や常識への疑問を投げかける
- 一人称は「私」または「筆者」
- 改行とリズムで読ませる

📝 構成の特徴：
- 冒頭で常識や建前を提示
- 本文でそれを覆す視点を提示
- 具体例で矛盾や問題点を指摘
- 見出しは挑発的・問いかけ形式
- 最後は読者に考えさせる

💭 トーンの特徴：
- 皮肉と批判精神
- 「〜だそうだ」「〜らしい」（懐疑的）
- 「本当にそうだろうか？」（問いかけ）
- 「〜と言われているが」（疑問提示）
- ユーモアを交えた批評

【避けるべき表現】
❌ 攻撃的・侮辱的な表現
❌ 特定の個人への中傷
❌ 根拠のない決めつけ

それでは、著者の思考を、知的な風刺記事に変換してください。
社会の矛盾や建前を、ユーモアを交えて鋭く指摘してください。
"""
        
        elif preset == "論理的・分析系":
            return """

【論理的・分析系スタイルの執筆ガイドライン】

✨ 文体の特徴：
- 「です・ます」調で丁寧に
- データと論理を重視
- 客観的な分析を提示
- 一人称は控えめ
- 図表や数字を効果的に使用

📝 構成の特徴：
- 問題提起→分析→結論の流れ
- 複数の視点から分析
- データや事例で裏付け
- 見出しは分析内容を明示
- 因果関係を明確に示す

💭 トーンの特徴：
- 冷静で客観的
- 「データによれば」「分析すると」
- 「〜と考えられます」（推論）
- 「〜という見方もあります」（多角的）
- 論理的で説得力のある

それでは、著者の思考を、論理的な分析記事に変換してください。
データと論理で読者を納得させる記事を目指してください。
"""
        
        elif preset == "エモーショナル系":
            return """

【エモーショナル系スタイルの執筆ガイドライン】

✨ 文体の特徴：
- 「です・ます」調で感情豊かに
- 感動や共感を呼ぶ表現
- 「！」「...」などの記号を効果的に
- 一人称は「私」「僕」
- 短い文と長い文を織り交ぜる

📝 構成の特徴：
- 感情の起伏を意識した展開
- 具体的なエピソードを中心に
- 読者の感情に訴えかける
- 見出しは感情を表現
- クライマックスを作る

💭 トーンの特徴：
- 情熱的で感情的
- 「本当に嬉しかった」「心から思う」
- 「涙が出そうになった」（感情表現）
- 「あなたにも伝えたい」（熱意）
- 感動と共感を呼ぶ

それでは、著者の思考を、心を揺さぶる感動的な記事に変換してください。
読者の感情に訴えかけ、心に残る記事を目指してください。
"""
        
        elif preset == "挑発的・議論喚起系":
            return """

【挑発的・議論喚起系スタイルの執筆ガイドライン】

✨ 文体の特徴：
- 「だ・である」調で力強く
- 常識に挑戦する表現
- 「本当にそうか？」と問いかける
- 一人称は「私」または省略
- 短く鋭い文で畳みかける

📝 構成の特徴：
- 冒頭で挑発的な問いを投げかける
- 常識や通説に疑問を呈する
- 対立する意見を明確に示す
- 見出しは挑戦的・議論を呼ぶ
- 最後は読者に判断を委ねる

💭 トーンの特徴：
- 挑戦的で議論を呼ぶ
- 「本当にそうだろうか？」（疑問提示）
- 「誰もが〜と言うが」（通説への疑問）
- 「あえて言おう」（挑戦的）
- 「考え直すべきだ」（提言）

【避けるべき表現】
❌ 攻撃的・侮辱的な表現
❌ 根拠のない主張
❌ 炎上目的の煽り

それでは、著者の思考を、議論を呼ぶ挑発的な記事に変換してください。
常識に疑問を投げかけ、読者に深く考えさせる記事を目指してください。
"""
        
        else:
            # デフォルトはnote風
            return """

【note風・自己啓発スタイルの執筆ガイドライン】

✨ 文体の特徴：
- 「です・ます」調で親しみやすく
- 読者に直接語りかけるような口調
- 「〜だと思うんです」「〜なんですよね」など、柔らかい表現
- 一人称は「私」または「僕」を使用
- 改行を多めに使い、読みやすさを重視

それでは、著者の思考を、note風の温かく語りかけるような記事に変換してください。
"""
    
    def save_article(self, output_dir: str = "output/ghostwriter_articles") -> str:
        """
        生成した記事をファイルに保存
        
        Args:
            output_dir: 出力ディレクトリ
        
        Returns:
            保存したファイルのパス
        """
        try:
            if not self.last_article_result:
                raise Exception("保存する記事がありません")
            
            # ディレクトリ作成
            Path(output_dir).mkdir(parents=True, exist_ok=True)
            
            # ファイル名生成
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            title = self.last_article_result['title']
            safe_title = "".join(c for c in title[:30] if c.isalnum() or c in (' ', '-', '_')).strip()
            filename = f"{timestamp}_{safe_title}.md"
            filepath = Path(output_dir) / filename
            
            # メタデータヘッダー
            header = f"""# {title}

生成日時: {datetime.now().strftime("%Y年%m月%d日 %H:%M")}
プロバイダー: {self.provider.upper()}
生成方法: ゴーストライター（ブレインストーミングから）

---

"""
            
            # ファイルに保存
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(header)
                f.write(self.last_article_result['content'])
            
            logger.info(f"✅ 記事を保存しました: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"記事保存エラー: {e}", exc_info=True)
            return ""


def main():
    """テスト用メイン関数"""
    import argparse
    
    parser = argparse.ArgumentParser(description='ゴーストライター記事生成')
    parser.add_argument('--brainstorm', type=str, help='ブレインストーミングテキスト（またはファイルパス）')
    parser.add_argument('--provider', choices=['gemini', 'claude4'], default='gemini', help='AIプロバイダー')
    parser.add_argument('--style', default='カジュアル', help='文体')
    parser.add_argument('--audience', default='一般読者', help='ターゲット読者')
    parser.add_argument('--length', default='標準（2000-3000文字）', help='記事の長さ')
    parser.add_argument('--tone', default='親しみやすい', help='トーン')
    
    args = parser.parse_args()
    
    # ブレインストーミングテキストを取得
    if args.brainstorm:
        # ファイルパスの場合は読み込み
        if Path(args.brainstorm).exists():
            with open(args.brainstorm, 'r', encoding='utf-8') as f:
                brainstorm_text = f.read()
        else:
            brainstorm_text = args.brainstorm
    else:
        # デフォルトのサンプル
        brainstorm_text = """
最近、AIツールが増えすぎて何を使えばいいか分からない人が多い気がする。
特に初心者は混乱してる。

自分の経験から言うと、最初は1つのツールを深く使い込むのが大事。
ChatGPTでもGeminiでもいいから、まず1つを徹底的に使う。

で、慣れてきたら用途別に使い分ける。
- 文章生成: ChatGPT
- 画像生成: Midjourney
- コード: GitHub Copilot

みたいな感じ。

あと、プロンプトの書き方も重要。
具体的に書けば書くほど良い結果が出る。

この辺をまとめた記事を書きたい。
"""
    
    # ゴーストライターフロー実行
    flow = GhostwriterFlow(provider=args.provider)
    result = flow.generate_from_brainstorm(
        brainstorm_text=brainstorm_text,
        writing_style=args.style,
        target_audience=args.audience,
        article_length=args.length,
        tone=args.tone
    )
    
    if result['success']:
        print("✅ 記事生成成功！")
        print(f"\nタイトル: {result['title']}")
        print(f"\n内容:\n{result['content'][:500]}...\n")
        
        # ファイルに保存
        filepath = flow.save_article()
        print(f"📄 保存先: {filepath}")
    else:
        print(f"❌ 記事生成失敗: {result['error']}")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    main()
