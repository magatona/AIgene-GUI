#!/usr/bin/env python3
"""
有料コンテンツ生成器

noteやココナラで販売可能な高品質有料コンテンツを生成するシステム
"""

import os
import sys
import logging
import json
import re
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
from datetime import datetime
from dotenv import load_dotenv

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from src.quality.originality_enhancer import OriginalityEnhancer

load_dotenv()
logger = logging.getLogger(__name__)

@dataclass
class PremiumContentStructure:
    """有料コンテンツの構造定義"""
    introduction: str
    main_sections: List[Dict[str, str]]
    practical_steps: List[str]
    checklists: List[str]
    case_studies: List[str]
    conclusion: str
    next_actions: List[str]

@dataclass
class PremiumContentResult:
    """有料コンテンツ生成結果"""
    success: bool
    content: str
    title: str
    slug: str
    meta_description: str
    structure: Optional[PremiumContentStructure]
    word_count: int
    content_type: str  # how_to, case_study, comprehensive_guide, insider_tips
    quality_score: float
    practical_value_score: float
    originality_score: Optional[float] = None
    similarity_results: Optional[List] = None
    unique_angles: Optional[List] = None
    differentiation_elements: Optional[List] = None
    error: Optional[str] = None
    model_used: Optional[str] = None

class ContentTemplate:
    """コンテンツテンプレートの基底クラス"""
    
    def __init__(self, template_type: str):
        self.template_type = template_type
        self.min_word_count = 3000
        
    def get_prompt_structure(self) -> str:
        """プロンプト構造を返す"""
        raise NotImplementedError
        
    def get_content_requirements(self) -> Dict[str, Any]:
        """コンテンツ要件を返す"""
        raise NotImplementedError

class HowToTemplate(ContentTemplate):
    """ハウツー記事テンプレート"""
    
    def __init__(self):
        super().__init__("how_to")
        
    def get_prompt_structure(self) -> str:
        return """
【ハウツー記事の構成】
1. 問題提起・価値提案（なぜこの方法が重要か）
2. 前提知識・準備（必要な知識・ツール・環境）
3. 詳細な手順解説（ステップバイステップ）
4. 実践的なチェックリスト（確認項目・注意点）
5. よくある失敗例と対処法
6. 応用・発展的な活用法
7. まとめ・次のアクション

【重要な要素】
- 具体的で実行可能な手順
- 各ステップの詳細な説明
- 実践的なチェックリスト
- 失敗を避けるためのコツ
- 読者が即座に実行できる内容
"""
        
    def get_content_requirements(self) -> Dict[str, Any]:
        return {
            "min_steps": 5,
            "checklist_items": 10,
            "practical_tips": 8,
            "common_mistakes": 5,
            "actionable_content": True
        }

class CaseStudyTemplate(ContentTemplate):
    """ケーススタディテンプレート"""
    
    def __init__(self):
        super().__init__("case_study")
        
    def get_prompt_structure(self) -> str:
        return """
【ケーススタディの構成】
1. 背景・課題設定（どのような問題があったか）
2. 分析・調査（問題の詳細分析）
3. 解決策の検討（複数のアプローチ）
4. 実施した解決策（具体的な手法・ツール）
5. 結果・成果（定量的・定性的な効果）
6. 学んだ教訓・ポイント
7. 他の場面への応用方法

【重要な要素】
- 具体的な事例・シナリオ
- 問題解決のプロセス
- 実際の結果・データ
- 再現可能な手法
- 他の状況への応用可能性
"""
        
    def get_content_requirements(self) -> Dict[str, Any]:
        return {
            "case_examples": 3,
            "analysis_depth": "detailed",
            "solution_steps": 7,
            "lessons_learned": 5,
            "application_scenarios": 4
        }

class ComprehensiveGuideTemplate(ContentTemplate):
    """包括ガイドテンプレート"""
    
    def __init__(self):
        super().__init__("comprehensive_guide")
        
    def get_prompt_structure(self) -> str:
        return """
【包括ガイドの構成】
1. 全体概要（分野の全体像・重要性）
2. 基礎知識（必須の基本概念）
3. 段階別詳細解説（初級→中級→上級）
4. 実践的な活用方法（具体的な使い方）
5. ツール・リソース紹介（おすすめツール）
6. トラブルシューティング（よくある問題と解決法）
7. 最新トレンド・将来展望

【重要な要素】
- 体系的で網羅的な内容
- 段階的な学習プロセス
- 実用的なリソース集
- 問題解決のガイド
- 最新情報の提供
"""
        
    def get_content_requirements(self) -> Dict[str, Any]:
        return {
            "coverage_depth": "comprehensive",
            "learning_stages": 3,
            "practical_examples": 10,
            "resource_links": 15,
            "troubleshooting_items": 8
        }

class InsiderTipsTemplate(ContentTemplate):
    """インサイダー情報テンプレート"""
    
    def __init__(self):
        super().__init__("insider_tips")
        
    def get_prompt_structure(self) -> str:
        return """
【インサイダー情報の構成】
1. 業界の裏側・知られざる事実
2. プロが使う秘密のテクニック
3. 効率化・最適化の隠れた方法
4. 業界関係者だけが知る情報
5. 将来性・投資価値の分析
6. 避けるべき落とし穴・リスク
7. 実践的な活用戦略

【重要な要素】
- 一般には知られていない情報
- 専門家レベルのテクニック
- 実用的で価値の高い知識
- 競合優位性を生む情報
- 具体的で実行可能な内容
"""
        
    def get_content_requirements(self) -> Dict[str, Any]:
        return {
            "insider_tips": 12,
            "expert_techniques": 8,
            "hidden_methods": 6,
            "risk_warnings": 5,
            "strategic_advice": 7
        }

class PremiumContentGenerator:
    """有料コンテンツ特化生成器"""
    
    def __init__(self, provider: str = "gemini"):
        """初期化
        
        Args:
            provider: AI プロバイダー ("gemini" または "claude")
        """
        self.provider = provider
        self.api_key = self._get_api_key()
        
        # テンプレート定義
        self.structure_templates = {
            "how_to": HowToTemplate(),
            "case_study": CaseStudyTemplate(),
            "comprehensive_guide": ComprehensiveGuideTemplate(),
            "insider_tips": InsiderTipsTemplate()
        }
        
        # 品質基準
        self.min_word_count = 3000
        self.quality_threshold = 80
        self.practical_value_threshold = 85
        
        # 独自性強化システム
        self.originality_enhancer = OriginalityEnhancer(provider)
        
        logger.info(f"有料コンテンツ生成器を初期化しました (プロバイダー: {provider})")
    
    def _get_api_key(self) -> str:
        """API キーを取得"""
        if self.provider == "gemini":
            api_key = os.getenv('GEMINI_API_KEY')
            if not api_key:
                raise ValueError("GEMINI_API_KEY環境変数が設定されていません")
        elif self.provider == "claude":
            api_key = os.getenv('CLAUDE_API_KEY')
            if not api_key:
                raise ValueError("CLAUDE_API_KEY環境変数が設定されていません")
        else:
            raise ValueError(f"サポートされていないプロバイダー: {self.provider}")
        
        return api_key
    
    def generate_premium_content(self, 
                                topic: str, 
                                content_type: str = "how_to",
                                target_platform: str = "note",
                                research_data: Optional[Dict] = None) -> PremiumContentResult:
        """高品質有料コンテンツ生成
        
        Args:
            topic: コンテンツのトピック
            content_type: コンテンツタイプ (how_to, case_study, comprehensive_guide, insider_tips)
            target_platform: ターゲットプラットフォーム (note, coconala, brain)
            research_data: 研究データ（オプション）
            
        Returns:
            PremiumContentResult: 生成結果
        """
        try:
            logger.info(f"🎯 有料コンテンツ生成開始: {topic} (タイプ: {content_type})")
            
            # テンプレート取得
            if content_type not in self.structure_templates:
                logger.warning(f"未知のコンテンツタイプ: {content_type}. デフォルトの how_to を使用")
                content_type = "how_to"
            
            template = self.structure_templates[content_type]
            
            # プロンプト構築
            prompt = self._build_premium_prompt(topic, template, target_platform, research_data)
            
            # コンテンツ生成
            if self.provider == "gemini":
                result = self._generate_with_gemini(prompt)
            elif self.provider == "claude":
                result = self._generate_with_claude(prompt)
            else:
                raise ValueError(f"サポートされていないプロバイダー: {self.provider}")
            
            if not result["success"]:
                return PremiumContentResult(
                    success=False,
                    content="",
                    title="",
                    slug="",
                    meta_description="",
                    structure=None,
                    word_count=0,
                    content_type=content_type,
                    quality_score=0.0,
                    practical_value_score=0.0,
                    error=result["error"]
                )
            
            # コンテンツ解析
            content_data = result["data"]
            content = content_data.get("content", "")
            word_count = len(content)
            
            # 構造解析
            structure = self._analyze_content_structure(content, template)
            
            # 品質評価
            quality_score = self._evaluate_quality(content, template)
            practical_value_score = self._evaluate_practical_value(content, template)
            
            # 文字数チェック
            if word_count < self.min_word_count:
                logger.warning(f"⚠️ 文字数不足: {word_count}/{self.min_word_count}")
                # 自動拡充を試行
                enhanced_content = self._enhance_content_length(content, topic, template)
                if enhanced_content:
                    content = enhanced_content
                    word_count = len(content)
                    logger.info(f"✅ コンテンツを拡充しました: {word_count}文字")
            
            # 独自性・オリジナリティ強化
            originality_score = None
            similarity_results = []
            unique_angles = []
            differentiation_elements = []
            
            try:
                logger.info("🔍 独自性・オリジナリティ強化を実行中...")
                
                # 競合コンテンツ情報を取得
                competitors = []
                if research_data and 'competitor_analysis' in research_data:
                    competitors = research_data['competitor_analysis']
                elif research_data and 'enhanced_google_results' in research_data:
                    # Google検索結果から競合情報を構築
                    competitors = [
                        {
                            'title': result.get('title', ''),
                            'url': result.get('link', ''),
                            'snippet': result.get('snippet', '')
                        }
                        for result in research_data['enhanced_google_results'][:10]
                    ]
                
                if competitors:
                    # 1. 類似性チェック
                    similarity_results = self.originality_enhancer.check_content_similarity(
                        content, competitors
                    )
                    
                    # 2. 独自の視点生成
                    content_gaps = research_data.get('content_gaps', []) if research_data else []
                    unique_angles = self.originality_enhancer.generate_unique_angles(
                        topic, competitors, content_gaps
                    )
                    
                    # 3. オリジナリティスコア算出
                    originality_score_obj = self.originality_enhancer.calculate_originality_score(
                        content, similarity_results, unique_angles
                    )
                    originality_score = originality_score_obj.total_score
                    
                    # 4. 差別化要素の追加（スコアが70点未満の場合）
                    if originality_score < 70:
                        logger.info(f"⚠️ オリジナリティスコア低下 ({originality_score:.1f}点) - 差別化要素を追加中...")
                        enhanced_content, differentiation_elements = self.originality_enhancer.add_differentiation_elements(
                            content, topic, originality_score_obj, unique_angles
                        )
                        
                        if enhanced_content != content:
                            content = enhanced_content
                            word_count = len(content)
                            logger.info(f"✅ 差別化要素を追加しました: {len(differentiation_elements)}個の要素")
                            
                            # 再評価
                            originality_score_obj = self.originality_enhancer.calculate_originality_score(
                                content, similarity_results, unique_angles
                            )
                            originality_score = originality_score_obj.total_score
                    
                    logger.info(f"✅ 独自性強化完了: オリジナリティスコア {originality_score:.1f}点")
                else:
                    logger.info("競合情報が不足しているため、独自性チェックをスキップします")
                    
            except Exception as e:
                logger.warning(f"独自性強化エラー: {e}")
            
            logger.info(f"✅ 有料コンテンツ生成完了: {word_count}文字 (品質: {quality_score:.1f}, 実用性: {practical_value_score:.1f}, 独自性: {originality_score or 'N/A'})")
            
            return PremiumContentResult(
                success=True,
                content=content,
                title=content_data.get("title", ""),
                slug=content_data.get("slug", ""),
                meta_description=content_data.get("meta_description", ""),
                structure=structure,
                word_count=word_count,
                content_type=content_type,
                quality_score=quality_score,
                practical_value_score=practical_value_score,
                originality_score=originality_score,
                similarity_results=similarity_results,
                unique_angles=unique_angles,
                differentiation_elements=differentiation_elements,
                error=None,
                model_used=result.get("model_used")
            )
            
        except Exception as e:
            logger.error(f"❌ 有料コンテンツ生成エラー: {e}")
            return PremiumContentResult(
                success=False,
                content="",
                title="",
                slug="",
                meta_description="",
                structure=None,
                word_count=0,
                content_type=content_type,
                quality_score=0.0,
                practical_value_score=0.0,
                error=str(e)
            )
    
    def _build_premium_prompt(self, 
                             topic: str, 
                             template: ContentTemplate, 
                             target_platform: str,
                             research_data: Optional[Dict] = None) -> str:
        """有料コンテンツ向けプロンプト構築"""
        
        # 研究データの統合
        research_context = ""
        if research_data:
            research_context = f"""
【研究データ】
{self._format_research_data(research_data)}
"""
        
        # プラットフォーム別の最適化指示
        platform_instructions = self._get_platform_instructions(target_platform)
        
        # アフィリエイトリンク指示
        affiliate_instruction = self._get_affiliate_instructions()
        
        return f"""
あなたは有料コンテンツ専門のライターです。以下のトピックについて、{target_platform}で300円以上の価値がある高品質な有料記事を生成してください。

【トピック】
{topic}

【コンテンツタイプ】
{template.template_type}

{template.get_prompt_structure()}

{research_context}

【有料コンテンツの品質基準】
- **実用性**: 読者が即座に実践できる具体的な内容
- **独自性**: 他では得られない価値ある情報
- **専門性**: 深い知識と洞察に基づく内容
- **完全性**: 包括的で網羅的な情報提供
- **実証性**: 具体例・事例・データに基づく説明

【必須要素】
✅ 3000文字以上の詳細な内容
✅ 実践的な手順・チェックリスト
✅ 具体的な事例・ケーススタディ
✅ 読者が行動を起こせる明確な指示
✅ 専門的だが理解しやすい説明
✅ 独自の視点・洞察・ノウハウ

【禁止事項】
❌ 表面的・一般的な情報のみ
❌ 抽象的で実行困難な内容
❌ 他で簡単に入手できる情報
❌ 実証されていない推測や憶測
❌ 読者に価値を提供しない内容

【文体・トーン】
- 専門的だが親しみやすい
- 読者の成功を真剣に考える姿勢
- 具体的で実践的
- 信頼性と権威性を感じさせる
- 読者に寄り添う温かみのある表現

【構造要件】
1. **価値提案の明確化** (導入部で読者が得られる価値を明示)
2. **段階的な情報提供** (基礎→応用→実践の流れ)
3. **実践的なツール提供** (チェックリスト・テンプレート・手順書)
4. **成功事例の紹介** (具体的なケーススタディ)
5. **次のアクション** (読者が取るべき具体的な行動)

{platform_instructions}

{affiliate_instruction}

【出力形式 - JSON】
必ず以下のキーを持つJSONオブジェクトとして出力してください。

{{
  "title": "有料記事にふさわしい魅力的なタイトル（最大60文字）",
  "slug": "premium-content-slug（英数字とハイフンのみ、小文字、最大50文字）",
  "meta_description": "160文字以内の価値を伝える説明",
  "content": "# 記事タイトル\\n\\n## はじめに... (ここに3000文字以上のMarkdown本文)"
}}

【重要】
- JSON形式を厳守し、それ以外のテキストは絶対に出力しないでください
- 有料コンテンツとして十分な価値を提供する内容にしてください
- 読者が「お金を払って良かった」と思える実用的な情報を含めてください
"""
    
    def _format_research_data(self, research_data: Dict) -> str:
        """研究データをフォーマット"""
        formatted = []
        
        if "sources" in research_data:
            formatted.append("【情報源】")
            for source in research_data["sources"][:5]:  # 上位5件
                formatted.append(f"- {source.get('title', 'N/A')}: {source.get('summary', 'N/A')}")
        
        if "trends" in research_data:
            formatted.append("\n【トレンド情報】")
            for trend in research_data["trends"][:3]:  # 上位3件
                formatted.append(f"- {trend}")
        
        if "competitors" in research_data:
            formatted.append("\n【競合分析】")
            for competitor in research_data["competitors"][:3]:  # 上位3件
                formatted.append(f"- {competitor.get('title', 'N/A')}: {competitor.get('approach', 'N/A')}")
        
        return "\n".join(formatted)
    
    def _get_platform_instructions(self, platform: str) -> str:
        """プラットフォーム別指示を取得"""
        instructions = {
            "note": """
【note最適化】
- 見出し構造を明確に（##, ###を適切に使用）
- 読みやすい段落分け
- 箇条書きや番号リストを効果的に活用
- 読者の共感を得る導入部
- SNSでシェアしたくなる価値ある内容
""",
            "coconala": """
【ココナラ最適化】
- サービス購入者向けの実用的な内容
- 明確な成果・結果を提示
- ステップバイステップの詳細手順
- 購入者が即座に実行できる具体性
- 追加サポートの価値を示唆
""",
            "brain": """
【Brain最適化】
- 有料部分と無料部分の明確な区別
- 章立て構造での体系的な情報提供
- 学習効果を高める構成
- 実践的なワークシートやテンプレート
- 継続的な価値提供を意識した内容
"""
        }
        
        return instructions.get(platform, instructions["note"])
    
    def _get_affiliate_instructions(self) -> str:
        """アフィリエイトリンク指示を取得"""
        amazon_tag = os.getenv("AMAZON_PARTNER_TAG", "")
        
        if amazon_tag:
            return f"""
【アフィリエイトリンク】
具体的な商品名（例: Adobe Creative Suite, iPhone 15 Pro）を言及する際は、
Markdownリンク形式 [商品名](https://www.amazon.co.jp/s?k=商品名&tag={amazon_tag}) で記載してください。
一般的なカテゴリー名（例: パソコン、スマートフォン）にはリンクを付けないでください。
"""
        else:
            return ""    

    def _generate_with_gemini(self, prompt: str) -> Dict[str, Any]:
        """Gemini でコンテンツ生成"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            
            # モデルリスト（優先順）
            model_names = [
                "gemini-2.5-pro",
                "gemini-2.0-flash-exp", 
                "gemini-1.5-pro-latest",
                "gemini-pro"
            ]
            
            for model_name in model_names:
                try:
                    logger.info(f"🤖 {model_name}で有料コンテンツ生成中...")
                    model = genai.GenerativeModel(model_name)
                    
                    response = model.generate_content(prompt)
                    
                    if response and hasattr(response, 'text') and response.text:
                        # JSON解析
                        content_data = self._parse_json_response(response.text)
                        
                        if content_data:
                            logger.info(f"✅ {model_name}で生成完了")
                            return {
                                "success": True,
                                "data": content_data,
                                "model_used": model_name
                            }
                    
                    logger.warning(f"⚠️ {model_name}からの応答が空でした")
                    continue
                    
                except Exception as e:
                    logger.warning(f"❌ {model_name}で生成失敗: {e}")
                    continue
            
            return {
                "success": False,
                "error": "すべてのGeminiモデルで生成に失敗しました"
            }
            
        except Exception as e:
            logger.error(f"Gemini生成エラー: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_with_claude(self, prompt: str) -> Dict[str, Any]:
        """Claude でコンテンツ生成"""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=self.api_key)
            
            response = client.messages.create(
                model="claude-3-5-sonnet-20241022",
                max_tokens=8000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            if response and response.content:
                content_text = response.content[0].text
                content_data = self._parse_json_response(content_text)
                
                if content_data:
                    logger.info("✅ Claudeで生成完了")
                    return {
                        "success": True,
                        "data": content_data,
                        "model_used": "claude-3-5-sonnet-20241022"
                    }
            
            return {
                "success": False,
                "error": "Claudeからの応答が空でした"
            }
            
        except Exception as e:
            logger.error(f"Claude生成エラー: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _parse_json_response(self, response_text: str) -> Optional[Dict[str, Any]]:
        """JSON レスポンスを解析"""
        try:
            # JSONブロックを探す（```json ... ```）
            json_match = re.search(r'```json\s*\n(.*?)\n```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
                return json.loads(json_str)
            
            # 生のJSONオブジェクトを探す（{ ... }）
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}')
            
            if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx+1]
                return json.loads(json_str)
            
            # フォールバック処理
            logger.warning("JSON形式が見つかりません。フォールバック処理を使用")
            return self._parse_fallback_response(response_text)
            
        except json.JSONDecodeError as e:
            logger.warning(f"JSON解析エラー: {e}")
            return self._parse_fallback_response(response_text)
        except Exception as e:
            logger.error(f"レスポンス解析エラー: {e}")
            return None
    
    def _parse_fallback_response(self, text: str) -> Dict[str, Any]:
        """フォールバック: テキストから情報を抽出"""
        lines = text.split('\n')
        title = ""
        content_lines = []
        
        # 最初の # で始まる行をタイトルとして抽出
        for i, line in enumerate(lines):
            stripped = line.strip()
            if stripped.startswith('# ') and not title:
                title = stripped[2:].strip()
                content_lines = lines[i:]
                break
        
        # タイトルが見つからない場合
        if not title:
            title = text[:100].replace('\n', ' ').strip()
            content_lines = lines
        
        # 本文を結合
        content = '\n'.join(content_lines).strip()
        
        # スラッグ生成
        slug = self._generate_slug(title)
        
        # メタディスクリプション
        meta_description = content[:160].replace('\n', ' ').strip()
        
        return {
            "title": title,
            "slug": slug,
            "meta_description": meta_description,
            "content": content
        }
    
    def _generate_slug(self, title: str) -> str:
        """スラッグ生成"""
        # 日本語を削除
        slug = ''.join(c for c in title if ord(c) < 128)
        # 小文字化
        slug = slug.lower()
        # 英数字とハイフンとスペース以外を削除
        slug = re.sub(r'[^\w\s-]', '', slug)
        # スペースをハイフンに変換
        slug = re.sub(r'[-\s]+', '-', slug)
        # 前後のハイフンを削除
        slug = slug.strip('-')
        # 最大50文字
        slug = slug[:50].strip('-')
        
        # スラッグが空の場合はデフォルト値
        if not slug:
            slug = f"premium-content-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        
        return slug
    
    def _analyze_content_structure(self, content: str, template: ContentTemplate) -> PremiumContentStructure:
        """コンテンツ構造を解析"""
        lines = content.split('\n')
        
        # セクション分析
        sections = []
        current_section = {"title": "", "content": ""}
        
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('##'):
                if current_section["title"]:
                    sections.append(current_section)
                current_section = {"title": stripped[2:].strip(), "content": ""}
            else:
                current_section["content"] += line + "\n"
        
        if current_section["title"]:
            sections.append(current_section)
        
        # 実践的要素の抽出
        practical_steps = self._extract_practical_steps(content)
        checklists = self._extract_checklists(content)
        case_studies = self._extract_case_studies(content)
        next_actions = self._extract_next_actions(content)
        
        # 導入部と結論部の抽出
        introduction = sections[0]["content"] if sections else ""
        conclusion = sections[-1]["content"] if len(sections) > 1 else ""
        
        return PremiumContentStructure(
            introduction=introduction,
            main_sections=sections[1:-1] if len(sections) > 2 else sections,
            practical_steps=practical_steps,
            checklists=checklists,
            case_studies=case_studies,
            conclusion=conclusion,
            next_actions=next_actions
        )
    
    def _extract_practical_steps(self, content: str) -> List[str]:
        """実践的手順を抽出"""
        steps = []
        lines = content.split('\n')
        
        for line in lines:
            stripped = line.strip()
            # 番号付きリストまたは手順を示すパターン
            if (re.match(r'^\d+\.', stripped) or 
                stripped.startswith('ステップ') or
                stripped.startswith('手順') or
                '方法' in stripped):
                steps.append(stripped)
        
        return steps[:10]  # 最大10個
    
    def _extract_checklists(self, content: str) -> List[str]:
        """チェックリストを抽出"""
        checklist_items = []
        lines = content.split('\n')
        
        for line in lines:
            stripped = line.strip()
            # チェックリスト形式のパターン
            if (stripped.startswith('- [ ]') or 
                stripped.startswith('☐') or
                stripped.startswith('✓') or
                'チェック' in stripped):
                checklist_items.append(stripped)
        
        return checklist_items[:15]  # 最大15個
    
    def _extract_case_studies(self, content: str) -> List[str]:
        """ケーススタディを抽出"""
        case_studies = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            # ケーススタディを示すパターン
            if ('事例' in stripped or 'ケース' in stripped or 
                '例：' in stripped or '実例' in stripped):
                # 次の数行も含めて抽出
                case_content = []
                for j in range(i, min(i+5, len(lines))):
                    if lines[j].strip():
                        case_content.append(lines[j].strip())
                    else:
                        break
                case_studies.append('\n'.join(case_content))
        
        return case_studies[:5]  # 最大5個
    
    def _extract_next_actions(self, content: str) -> List[str]:
        """次のアクションを抽出"""
        actions = []
        lines = content.split('\n')
        
        for line in lines:
            stripped = line.strip()
            # アクションを示すパターン
            if ('今すぐ' in stripped or '実践' in stripped or 
                '行動' in stripped or 'アクション' in stripped or
                '始めましょう' in stripped):
                actions.append(stripped)
        
        return actions[:8]  # 最大8個
    
    def _evaluate_quality(self, content: str, template: ContentTemplate) -> float:
        """品質評価"""
        score = 0.0
        max_score = 100.0
        
        # 文字数評価 (20点)
        word_count = len(content)
        if word_count >= 3000:
            score += 20
        elif word_count >= 2000:
            score += 15
        elif word_count >= 1000:
            score += 10
        else:
            score += 5
        
        # 構造評価 (20点)
        sections = len(re.findall(r'^##', content, re.MULTILINE))
        if sections >= 5:
            score += 20
        elif sections >= 3:
            score += 15
        else:
            score += 10
        
        # 実用性評価 (25点)
        practical_elements = (
            len(re.findall(r'^\d+\.', content, re.MULTILINE)) +  # 番号リスト
            len(re.findall(r'^- ', content, re.MULTILINE)) +     # 箇条書き
            len(re.findall(r'手順|方法|ステップ', content)) +      # 手順関連
            len(re.findall(r'チェック|確認|注意', content))        # チェック関連
        )
        
        if practical_elements >= 20:
            score += 25
        elif practical_elements >= 15:
            score += 20
        elif practical_elements >= 10:
            score += 15
        else:
            score += 10
        
        # 専門性評価 (20点)
        expertise_indicators = (
            len(re.findall(r'具体的|詳細|専門|技術|分析', content)) +
            len(re.findall(r'データ|統計|研究|調査', content)) +
            len(re.findall(r'事例|ケース|実例|経験', content))
        )
        
        if expertise_indicators >= 15:
            score += 20
        elif expertise_indicators >= 10:
            score += 15
        else:
            score += 10
        
        # 独自性評価 (15点)
        originality_indicators = (
            len(re.findall(r'独自|オリジナル|新しい|革新', content)) +
            len(re.findall(r'秘密|コツ|ポイント|テクニック', content)) +
            len(re.findall(r'裏技|ノウハウ|知識|洞察', content))
        )
        
        if originality_indicators >= 10:
            score += 15
        elif originality_indicators >= 5:
            score += 12
        else:
            score += 8
        
        return min(score, max_score)
    
    def _evaluate_practical_value(self, content: str, template: ContentTemplate) -> float:
        """実用価値評価"""
        score = 0.0
        max_score = 100.0
        
        # 実行可能性 (30点)
        actionable_elements = (
            len(re.findall(r'^\d+\.', content, re.MULTILINE)) +  # 手順
            len(re.findall(r'実践|実行|行動|試す', content)) +     # 実行関連
            len(re.findall(r'今すぐ|すぐに|即座に', content))      # 即効性
        )
        
        if actionable_elements >= 15:
            score += 30
        elif actionable_elements >= 10:
            score += 25
        else:
            score += 15
        
        # 具体性 (25点)
        concrete_elements = (
            len(re.findall(r'例：|例えば|具体的には', content)) +
            len(re.findall(r'\d+%|\d+円|\d+時間|\d+分', content)) +  # 数値
            len(re.findall(r'ツール|サービス|アプリ|ソフト', content))  # 具体的ツール
        )
        
        if concrete_elements >= 12:
            score += 25
        elif concrete_elements >= 8:
            score += 20
        else:
            score += 12
        
        # 完全性 (25点)
        completeness_elements = (
            len(re.findall(r'準備|前提|必要|条件', content)) +      # 前提条件
            len(re.findall(r'注意|警告|リスク|問題', content)) +     # 注意事項
            len(re.findall(r'まとめ|結論|総括', content))           # まとめ
        )
        
        if completeness_elements >= 10:
            score += 25
        elif completeness_elements >= 6:
            score += 20
        else:
            score += 12
        
        # 価値提供 (20点)
        value_elements = (
            len(re.findall(r'効果|結果|成果|メリット', content)) +
            len(re.findall(r'改善|向上|最適化|効率', content)) +
            len(re.findall(r'節約|短縮|削減|簡単', content))
        )
        
        if value_elements >= 8:
            score += 20
        elif value_elements >= 5:
            score += 15
        else:
            score += 10
        
        return min(score, max_score)
    
    def _enhance_content_length(self, content: str, topic: str, template: ContentTemplate) -> Optional[str]:
        """コンテンツ長を拡充"""
        try:
            logger.info("📝 コンテンツ拡充を実行中...")
            
            enhancement_prompt = f"""
以下のコンテンツを3000文字以上になるよう拡充してください。

【元のコンテンツ】
{content}

【拡充の方針】
- 既存の内容を削除せず、追加・詳細化のみ行う
- より具体的な事例・手順・説明を追加
- 実用的なチェックリスト・テンプレートを追加
- 読者の疑問に答える詳細な解説を追加
- 関連する応用例・発展的な内容を追加

【出力形式】
拡充されたMarkdownコンテンツをそのまま出力してください（JSON形式は不要）
"""
            
            if self.provider == "gemini":
                result = self._generate_with_gemini(enhancement_prompt)
            else:
                result = self._generate_with_claude(enhancement_prompt)
            
            if result["success"]:
                enhanced_content = result["data"].get("content", content)
                if len(enhanced_content) > len(content):
                    return enhanced_content
            
            return None
            
        except Exception as e:
            logger.warning(f"コンテンツ拡充エラー: {e}")
            return None
    
    def generate_practical_checklist(self, topic: str, content_type: str = "general") -> List[str]:
        """実用的チェックリスト自動生成"""
        try:
            logger.info(f"📋 チェックリスト生成: {topic}")
            
            checklist_prompt = f"""
以下のトピックについて、実用的なチェックリストを生成してください。

【トピック】
{topic}

【チェックリストの要件】
- 10-15項目の具体的なチェック項目
- 実際に確認・実行可能な内容
- 重要度順に並べる
- 各項目は簡潔で明確
- 読者が迷わず実行できる内容

【出力形式】
- [ ] チェック項目1
- [ ] チェック項目2
...

上記の形式で出力してください。
"""
            
            if self.provider == "gemini":
                result = self._generate_with_gemini(checklist_prompt)
            else:
                result = self._generate_with_claude(checklist_prompt)
            
            if result["success"]:
                response_text = result["data"].get("content", "")
                # チェックリスト項目を抽出
                checklist_items = []
                for line in response_text.split('\n'):
                    stripped = line.strip()
                    if stripped.startswith('- [ ]'):
                        checklist_items.append(stripped)
                
                logger.info(f"✅ チェックリスト生成完了: {len(checklist_items)}項目")
                return checklist_items
            
            return []
            
        except Exception as e:
            logger.error(f"チェックリスト生成エラー: {e}")
            return []

    def enhance_originality(self, content: str, topic: str, 
                          competitors: List[Dict[str, Any]] = None,
                          content_gaps: List[Dict[str, Any]] = None) -> Dict[str, Any]:
        """独自性・オリジナリティを強化
        
        Args:
            content: 強化対象のコンテンツ
            topic: トピック
            competitors: 競合コンテンツ（オプション）
            content_gaps: コンテンツギャップ（オプション）
            
        Returns:
            強化結果辞書
        """
        try:
            logger.info("🔍 独自性・オリジナリティ強化を開始")
            
            # デフォルト値の設定
            if competitors is None:
                competitors = []
            if content_gaps is None:
                content_gaps = []
            
            # 1. 類似性チェック
            similarity_results = []
            if competitors:
                similarity_results = self.originality_enhancer.check_content_similarity(
                    content, competitors
                )
                logger.info(f"類似性チェック完了: {len(similarity_results)}件の競合を分析")
            
            # 2. 独自の視点生成
            unique_angles = self.originality_enhancer.generate_unique_angles(
                topic, competitors, content_gaps
            )
            logger.info(f"独自視点生成完了: {len(unique_angles)}個の視点を生成")
            
            # 3. オリジナリティスコア算出
            originality_score_obj = self.originality_enhancer.calculate_originality_score(
                content, similarity_results, unique_angles
            )
            
            # 4. 差別化要素の追加（必要に応じて）
            enhanced_content = content
            differentiation_elements = []
            
            if originality_score_obj.total_score < 70:
                logger.info(f"オリジナリティスコア低下 ({originality_score_obj.total_score:.1f}点) - 差別化要素を追加")
                enhanced_content, differentiation_elements = self.originality_enhancer.add_differentiation_elements(
                    content, topic, originality_score_obj, unique_angles
                )
                
                # 再評価
                if enhanced_content != content:
                    originality_score_obj = self.originality_enhancer.calculate_originality_score(
                        enhanced_content, similarity_results, unique_angles
                    )
                    logger.info(f"差別化要素追加後のスコア: {originality_score_obj.total_score:.1f}点")
            
            result = {
                'success': True,
                'enhanced_content': enhanced_content,
                'originality_score': originality_score_obj.total_score,
                'originality_grade': originality_score_obj.grade,
                'similarity_results': similarity_results,
                'unique_angles': unique_angles,
                'differentiation_elements': differentiation_elements,
                'improvement_applied': enhanced_content != content
            }
            
            logger.info(f"✅ 独自性強化完了: スコア {originality_score_obj.total_score:.1f}点 (グレード: {originality_score_obj.grade})")
            return result
            
        except Exception as e:
            logger.error(f"独自性強化エラー: {e}")
            return {
                'success': False,
                'error': str(e),
                'enhanced_content': content,
                'originality_score': 0.0,
                'originality_grade': 'D'
            }
    
    def check_similarity_with_competitors(self, content: str, 
                                        competitors: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """競合コンテンツとの類似性をチェック
        
        Args:
            content: チェック対象のコンテンツ
            competitors: 競合コンテンツのリスト
            
        Returns:
            類似性チェック結果のリスト
        """
        try:
            similarity_results = self.originality_enhancer.check_content_similarity(
                content, competitors
            )
            
            # 結果を辞書形式に変換
            results = []
            for result in similarity_results:
                results.append({
                    'competitor_title': result.competitor_title,
                    'competitor_url': result.competitor_url,
                    'similarity_score': result.similarity_score,
                    'similarity_percentage': result.similarity_score * 100,
                    'overlap_percentage': result.overlap_percentage,
                    'similar_sections': result.similar_sections,
                    'risk_level': self._get_similarity_risk_level(result.similarity_score)
                })
            
            return results
            
        except Exception as e:
            logger.error(f"類似性チェックエラー: {e}")
            return []
    
    def _get_similarity_risk_level(self, similarity_score: float) -> str:
        """類似度スコアからリスクレベルを判定"""
        if similarity_score >= 0.85:
            return 'HIGH'  # 高リスク
        elif similarity_score >= 0.70:
            return 'MEDIUM'  # 中リスク
        elif similarity_score >= 0.50:
            return 'LOW'  # 低リスク
        else:
            return 'SAFE'  # 安全

# テスト用のコード
if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)
    
    def test_premium_content_generation():
        print("有料コンテンツ生成テスト")
        try:
            generator = PremiumContentGenerator(provider="gemini")
            
            test_cases = [
                {
                    "topic": "副業で月10万円稼ぐためのWebライティング完全ガイド",
                    "content_type": "how_to",
                    "platform": "note"
                },
                {
                    "topic": "成功するオンラインコース作成の秘訣",
                    "content_type": "insider_tips", 
                    "platform": "coconala"
                }
            ]
            
            for i, test_case in enumerate(test_cases, 1):
                print(f"\n=== テストケース {i} ===")
                print(f"トピック: {test_case['topic']}")
                print(f"タイプ: {test_case['content_type']}")
                print(f"プラットフォーム: {test_case['platform']}")
                
                result = generator.generate_premium_content(
                    topic=test_case["topic"],
                    content_type=test_case["content_type"],
                    target_platform=test_case["platform"]
                )
                
                if result.success:
                    print("✅ 生成成功")
                    print(f"  タイトル: {result.title}")
                    print(f"  文字数: {result.word_count}")
                    print(f"  品質スコア: {result.quality_score:.1f}")
                    print(f"  実用価値スコア: {result.practical_value_score:.1f}")
                    print(f"  使用モデル: {result.model_used}")
                    
                    if result.structure:
                        print(f"  実践的手順: {len(result.structure.practical_steps)}個")
                        print(f"  チェックリスト: {len(result.structure.checklists)}個")
                        print(f"  ケーススタディ: {len(result.structure.case_studies)}個")
                else:
                    print(f"❌ 生成失敗: {result.error}")
                    
        except Exception as e:
            print(f"テスト実行中にエラーが発生しました: {e}")
    
    def test_checklist_generation():
        print("\nチェックリスト生成テスト")
        try:
            generator = PremiumContentGenerator(provider="gemini")
            
            topic = "ブログ記事のSEO最適化"
            checklist = generator.generate_practical_checklist(topic)
            
            print(f"トピック: {topic}")
            print(f"生成されたチェックリスト ({len(checklist)}項目):")
            for item in checklist:
                print(f"  {item}")
                
        except Exception as e:
            print(f"チェックリストテスト中にエラーが発生しました: {e}")
    
    if len(sys.argv) > 1 and sys.argv[1] == "checklist":
        test_checklist_generation()
    else:
        test_premium_content_generation()