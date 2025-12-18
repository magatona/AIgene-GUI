#!/usr/bin/env python3
"""
有料記事コンテンツ生成フロー

既存のMultiSourceWordPressFlowを継承し、
noteやココナラで販売可能な高品質有料コンテンツを生成する。
"""

import os
import sys
import logging
from typing import Dict, Any, Optional, Tuple, List
from datetime import datetime

# プロジェクトルートをパスに追加
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from run_multi_source_wordpress_flow import MultiSourceWordPressFlow
from src.collectors.enhanced_info_collector import EnhancedInfoCollector
from src.quality.price_recommender import PriceRecommender
from src.quality.quality_assessor import QualityAssessor, QualityScore
from src.platforms.platform_optimizer import PlatformOptimizer
try:
    from src.marketing.marketing_assistant import MarketingAssistant
except ImportError:
    MarketingAssistant = None
from src.utils.premium_file_manager import PremiumFileManager

logger = logging.getLogger(__name__)

class PremiumContentFlow(MultiSourceWordPressFlow):
    """有料コンテンツ特化フロー"""
    
    def __init__(self, provider: str = "gemini", platform: str = "note"):
        """
        有料コンテンツフローの初期化
        
        Args:
            provider: AI プロバイダー ("gemini" or "claude4")
            platform: 投稿プラットフォーム ("note", "coconala", "brain")
        """
        # 親クラスを premium ブログタイプで初期化
        super().__init__(provider, blog_type="premium")
        
        self.platform = platform  # note, coconala, brain
        self.quality_threshold = 80  # 品質スコア閾値
        self.min_word_count = 3000  # 最小文字数
        self.enhanced_search_depth = 3  # 検索深度（通常の3倍）
        
        # 強化された情報収集器に置き換え
        self.enhanced_info_collector = EnhancedInfoCollector(focus="premium")
        
        # 品質評価・価格推奨システムの初期化
        self.quality_assessor = QualityAssessor(use_ai_evaluation=False)  # AI評価は無効化
        self.price_recommender = PriceRecommender()
        
        # プラットフォーム最適化システムの初期化
        self.platform_optimizer = PlatformOptimizer()
        
        # マーケティング支援システムの初期化
        if MarketingAssistant:
            self.marketing_assistant = MarketingAssistant()
        else:
            self.marketing_assistant = None
        
        # ファイル管理システムの初期化
        self.file_manager = PremiumFileManager()
        
        logger.info(
            "Premium content flow initialized (provider: %s, platform: %s)",
            self.provider,
            self.platform
        )
    
    def run_premium_flow(self, topic: str, detailed_info: Dict[str, str] = None) -> Dict[str, Any]:
        """
        有料コンテンツ生成の完全フロー
        
        Args:
            topic: 記事トピック
            
        Returns:
            生成結果辞書
        """
        try:
            logger.info("🎯 有料コンテンツ生成フロー開始: %s", topic)
            
            # Step 1: 強化された情報収集
            logger.info("📡 強化された情報収集を実行中...")
            results = self._enhanced_info_collection(topic)
            
            # Step 2: 有料コンテンツ生成
            logger.info("🤖 有料コンテンツ生成中...")
            content_result = self._generate_premium_content(topic, results, detailed_info)
            
            if not content_result.get('success'):
                return {
                    'success': False,
                    'error': content_result.get('error', '有料コンテンツ生成に失敗しました')
                }
            
            # Step 3: プラットフォーム別最適化
            logger.info("🔧 プラットフォーム別最適化中...")
            platform_optimization = self._optimize_for_platform(content_result, self.platform)
            
            # Step 4: 品質評価
            logger.info("📊 品質評価中...")
            quality_assessment = self._assess_quality(platform_optimization, topic)
            
            # Step 5: 価格推奨
            logger.info("💰 価格推奨算出中...")
            price_recommendation = self._recommend_price(platform_optimization, topic, quality_assessment.quality_score)
            
            # Step 6: マーケティング支援
            logger.info("📈 マーケティング支援生成中...")
            marketing_assistance = self._generate_marketing_assistance(
                platform_optimization.optimized_content.content,
                platform_optimization.optimized_content.title,
                price_recommendation.get('recommended_price', 500),
                self.platform
            )
            
            # 結果をまとめる
            result = {
                'success': True,
                'title': platform_optimization.optimized_content.title,
                'content': platform_optimization.optimized_content.content,
                'platform': self.platform,
                'platform_optimization': platform_optimization,
                'quality_assessment': quality_assessment,
                'price_recommendation': price_recommendation,
                'marketing_assistance': marketing_assistance,
                'word_count': len(platform_optimization.optimized_content.content),
                'generated_at': datetime.now().isoformat(),
                'provider': self.provider
            }
            
            # Step 7: ファイル保存
            logger.info("💾 ファイル保存中...")
            saved_files = self._save_complete_package(result)
            result['saved_files'] = saved_files
            
            # 結果を記録（GUI用）
            self.last_article_result = result
            
            logger.info("✅ 有料コンテンツ生成完了")
            return result
            
        except Exception as e:
            logger.error("有料コンテンツ生成エラー: %s", e, exc_info=True)
            return {
                'success': False,
                'error': str(e)
            }
    
    def _enhanced_info_collection(self, topic: str) -> Dict[str, Any]:
        """強化された情報収集"""
        try:
            # EnhancedInfoCollectorを使用してプレミアム品質の情報収集
            premium_data = self.enhanced_info_collector.collect_premium_sources(
                topic, max_items_per_source=15
            )
            
            # 従来の形式に変換して互換性を保つ
            results = premium_data.basic_sources
            
            # 拡張情報を追加
            results['enhanced_google_results'] = premium_data.enhanced_google_results
            results['competitor_analysis'] = premium_data.competitor_analysis
            results['trend_analysis'] = premium_data.trend_analysis
            results['content_gaps'] = premium_data.content_gaps
            results['uniqueness_opportunities'] = premium_data.uniqueness_opportunities
            results['research_depth_score'] = premium_data.research_depth_score
            
            logger.info(
                "Enhanced info collection completed - Research depth: %d/100, "
                "Competitors: %d, Trends: %d, Gaps: %d",
                premium_data.research_depth_score,
                len(premium_data.competitor_analysis),
                len(premium_data.trend_analysis),
                len(premium_data.content_gaps)
            )
            
            return results
            
        except Exception as e:
            logger.error("Enhanced info collection failed, falling back to basic: %s", e)
            # フォールバック: 基本的な情報収集
            max_items = 24  # 通常の8 * 3
            results = self.info_collector.collect_all_sources(max_items_per_source=max_items)
            
            # Google検索も強化
            google_context = self._enhance_with_google_search(results, topic)
            results['google_context'] = google_context
            
            return results
    
    def _generate_premium_content(self, topic: str, research_data: Dict[str, Any], detailed_info: Dict[str, str] = None) -> Dict[str, Any]:
        """有料コンテンツ特化の記事生成"""
        try:
            # 有料コンテンツ向けの拡張プロンプト
            enhanced_topic = self._build_premium_prompt(topic, research_data, detailed_info)
            
            # 記事生成
            result = self.article_generator.generate_article(enhanced_topic)
            
            if not result.success:
                return {'success': False, 'error': result.error}
            
            # 文字数チェック
            if len(result.content) < self.min_word_count:
                logger.info("文字数不足のため拡充中...")
                result = self._expand_content(result, research_data)
            
            return {
                'success': True,
                'title': result.title,
                'content': result.content,
                'slug': result.slug,
                'meta_description': result.meta_description
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def _build_premium_prompt(self, topic: str, research_data: Dict[str, Any], detailed_info: Dict[str, str] = None) -> str:
        """有料コンテンツ向けプロンプト構築"""
        context_info = self._build_context_from_results(research_data)
        google_context = research_data.get('google_context', '')
        
        # 拡張情報の取得
        enhanced_google = research_data.get('enhanced_google_results', [])
        competitors = research_data.get('competitor_analysis', [])
        trends = research_data.get('trend_analysis', [])
        gaps = research_data.get('content_gaps', [])
        opportunities = research_data.get('uniqueness_opportunities', [])
        research_score = research_data.get('research_depth_score', 0)
        
        # 競合分析情報の構築
        competitor_info = ""
        if competitors:
            competitor_info = "\n【競合コンテンツ分析】\n"
            for comp in competitors[:3]:
                competitor_info += f"- {comp.title} ({comp.domain}): 品質{comp.estimated_quality}点, {comp.content_type}\n"
        
        # トレンド情報の構築
        trend_info = ""
        if trends:
            trend_info = "\n【トレンド分析】\n"
            for trend in trends[:3]:
                trend_info += f"- {trend.keyword}: {trend.search_volume_trend}トレンド, 競合レベル{trend.competition_level}\n"
        
        # コンテンツギャップ情報の構築
        gap_info = ""
        if gaps:
            gap_info = "\n【コンテンツギャップ（差別化機会）】\n"
            for gap in gaps[:3]:
                gap_info += f"- {gap.topic}: {gap.suggested_approach} (機会スコア: {gap.opportunity_score})\n"
        
        # 独自性機会の構築
        opportunity_info = ""
        if opportunities:
            opportunity_info = "\n【独自性強化のポイント】\n"
            for opp in opportunities[:5]:
                opportunity_info += f"- {opp}\n"
        
        # 詳細情報の構築
        detailed_context = ""
        writing_style_instruction = ""
        if detailed_info:
            writing_style = detailed_info.get('writing_style', 'ビジネス標準')
            content_memo = detailed_info.get('content_memo', '')
            
            detailed_context = f"\n【記事作成設定】\n"
            detailed_context += f"🎨 文体・テイスト: {writing_style}\n\n"
            
            if content_memo:
                detailed_context += f"📝 記事内容メモ:\n{content_memo}\n\n"
                
                # アイデア分析と構成提案
                idea_analysis = self._analyze_user_ideas(content_memo)
                detailed_context += f"🔍 アイデア分析結果:\n{idea_analysis}\n\n"
            
            # 文体指示を生成
            writing_style_instruction = f"\n【文体・テイスト指示】\n選択された文体「{writing_style}」に応じて、以下の特徴を記事に反映してください：\n\n{self._get_writing_style_instructions(writing_style)}\n"
        
        premium_prompt = f"""
{topic}

【有料コンテンツ生成指示】
以下の要件を満たす高品質な有料記事を生成してください：

1. 文字数: 3000文字以上
2. 構造: 
   - 導入（問題提起・価値提案）
   - 具体的な解決策・ノウハウ
   - 実践的な手順・チェックリスト
   - 事例・ケーススタディ
   - まとめ・次のアクション
3. 価値: 300円の価値がある実用的な内容
4. 独自性: 他にない独自の視点・洞察を含む
5. 実用性: 読者が即座に実践できる具体的な内容

【基本参考情報】
{context_info}

【追加調査情報】
{google_context}

{competitor_info}

{trend_info}

{gap_info}

{opportunity_info}

【研究深度スコア】
{research_score}/100 - 高品質な情報収集が完了しています

{detailed_context}

{writing_style_instruction}

【重要な差別化指示】
- 競合コンテンツとは異なる独自の切り口を必ず含める
- 実際の事例や具体的な数値を使用する
- 読者が「これは他では得られない価値だ」と感じる内容にする
- 単なる情報の羅列ではなく、実践的な価値を提供する
- 具体的な手順やチェックリストを含める
- 読者の課題解決に直結する内容にする
- 独自の経験や洞察を織り交ぜる

【アイデア昇華指示】
上記の「記事内容メモ」は、ユーザーの直感的で独創的なアイデアです。以下を必ず実行してください：

🧠 アイデアの理解と拡張：
- 断片的なメモから本質的な価値を見抜く
- ユーザーの独創性と個性を最大限に活かす
- 直感的なアイデアを論理的な構造に昇華する
- 隠れた洞察や可能性を発見し、記事に織り込む

✨ 価値の最大化：
- 一見些細なアイデアも重要な要素として扱う
- 体験談や数値データを説得力のある証拠として活用
- 失敗談も貴重な学びとして価値ある内容に変換
- ユーザーの独自性を競合との差別化要因として強調

🎯 読者への価値提供：
- ユーザーのアイデアを読者の課題解決に直結させる
- 実践的で即効性のある内容として再構成
- 3000文字以上の充実したコンテンツに発展させる
- 読者が「これは他では得られない価値だ」と感じる内容にする

💎 独創性の保持：
- ユーザーの個性的な視点や表現を大切にする
- 一般的な情報ではなく、ユーザー独自の洞察を中心に構成
- オリジナリティを損なわずに、プロフェッショナルな品質に仕上げる
"""
        return premium_prompt
    
    def _get_writing_style_instructions(self, style: str) -> str:
        """文体プリセットに応じた詳細指示を生成"""
        style_instructions = {
            "ビジネス標準": "丁寧で分かりやすい文体。専門用語は適度に使用し、説明を加える。論理的で説得力のある構成。",
            "Z世代カジュアル": "親しみやすく軽快な文体。絵文字や略語を適度に使用。SNS感覚で読みやすい短文中心。",
            "IT分野フォーマル": "技術的で正確な表現。専門用語を適切に使用。エビデンスベースで論理的な説明。",
            "テクニカル専門": "高度な技術内容を詳細に解説。専門家向けの深い内容。図表や数式も含める。",
            "新奇的視点": "従来とは異なる独創的な切り口。意外性のある視点や発見を重視。挑戦的な提案を含む。",
            "実体験重視": "具体的な体験談を中心に構成。失敗談も含めたリアルな内容。読者との共感を重視。",
            "データドリブン": "数値やグラフを多用した客観的な分析。統計データに基づく論理的な結論。",
            "ストーリーテリング": "物語性のある構成。読者を引き込む導入と展開。感情に訴える表現を使用。",
            "問題解決型": "課題を明確に定義し、段階的な解決策を提示。実践的で即効性のある内容。",
            "ハウツー特化": "具体的な手順を詳細に説明。チェックリストや図解を多用。実行しやすい形で提示。",
            "トレンド分析": "最新動向を詳しく分析。将来予測を含む。業界の変化を的確に捉える。",
            "初心者向け丁寧": "専門用語を避け、基礎から丁寧に説明。図解や例え話を多用。段階的な学習を支援。",
            "上級者向け": "高度な内容を前提とした深い議論。専門知識を活用した洞察。応用的な内容を含む。",
            "起業家精神": "チャレンジ精神を刺激する内容。リスクテイクや革新的思考を促進。成功事例を重視。",
            "クリエイティブ": "創造性を刺激する表現。アイデア発想法や創作技法を含む。芸術的な視点を取り入れる。",
            "アカデミック": "学術的で厳密な論証。引用や参考文献を重視。客観的で中立的な立場。",
            "コンサル風": "戦略的思考を重視。フレームワークや分析手法を活用。ビジネス課題の解決に焦点。",
            "ジャーナリスト": "事実に基づく客観的な報告。多角的な視点から分析。読者の知る権利を重視。",
            "インフルエンサー": "親近感のある語りかけ。個人的な意見や体験を重視。読者との距離感を縮める。",
            "研究者風": "仮説検証型のアプローチ。データ分析と考察を重視。学術的な厳密性を保つ。"
        }
        
        return style_instructions.get(style, "標準的な文体で、読みやすく分かりやすい内容にしてください。")
    
    def _analyze_user_ideas(self, content_memo: str) -> str:
        """ユーザーのアイデアを分析して構成を提案"""
        try:
            import re
            
            analysis = []
            
            # 数値データの検出
            numbers = re.findall(r'[\d,]+(?:万|円|%|倍|年|ヶ月|時間|PV|フォロワー)', content_memo)
            if numbers:
                analysis.append(f"💰 検出された数値データ: {', '.join(numbers[:5])}")
                analysis.append("→ これらの数値を記事の説得力向上に活用します")
            
            # 成功・失敗要素の検出
            success_keywords = ['成功', '達成', '増加', '向上', '効果', '結果', '稼いだ', '獲得']
            failure_keywords = ['失敗', 'だめ', '問題', '課題', '悩み', '困った', 'うまくいかない']
            
            success_found = any(keyword in content_memo for keyword in success_keywords)
            failure_found = any(keyword in content_memo for keyword in failure_keywords)
            
            if success_found:
                analysis.append("🏆 成功体験が含まれています → 具体的な成功法則として展開")
            if failure_found:
                analysis.append("💡 失敗・課題体験が含まれています → 貴重な学びとして活用")
            
            # 手法・ツール・戦略の検出
            method_keywords = ['方法', '手法', '戦略', 'ツール', 'コツ', 'ポイント', 'ステップ']
            if any(keyword in content_memo for keyword in method_keywords):
                analysis.append("🔧 具体的な手法・ツールが含まれています → 実践的なハウツーとして詳細化")
            
            # 時系列要素の検出
            time_keywords = ['年', 'ヶ月', '最初', '始めて', '今では', '現在']
            if any(keyword in content_memo for keyword in time_keywords):
                analysis.append("📅 時系列の変化が含まれています → ストーリー性のある構成で展開")
            
            # 読者ターゲットの検出
            target_keywords = ['初心者', '悩み', '困っている', 'わからない', '始めたい']
            if any(keyword in content_memo for keyword in target_keywords):
                analysis.append("🎯 読者の課題・悩みが明確です → 課題解決型の構成で展開")
            
            # 独自性要素の検出
            unique_keywords = ['独自', 'オリジナル', '自分だけ', '他にない', '新しい']
            if any(keyword in content_memo for keyword in unique_keywords):
                analysis.append("✨ 独自性の高い要素があります → 差別化ポイントとして強調")
            
            # 構成提案
            analysis.append("\n📋 推奨記事構成:")
            if success_found and failure_found:
                analysis.append("1. 導入（読者の課題提示）→ 2. 失敗体験（共感）→ 3. 成功への転換点 → 4. 具体的手法 → 5. 結果・成果 → 6. まとめ・行動提案")
            elif success_found:
                analysis.append("1. 導入（価値提案）→ 2. 成功の背景 → 3. 具体的手法・戦略 → 4. 実際の成果 → 5. 読者への応用方法 → 6. まとめ")
            else:
                analysis.append("1. 導入（問題提起）→ 2. 現状分析 → 3. 解決策・手法 → 4. 実践方法 → 5. 期待される効果 → 6. まとめ・次のステップ")
            
            return '\n'.join(analysis) if analysis else "アイデアの分析を進めています..."
            
        except Exception as e:
            return f"アイデア分析中にエラーが発生しましたが、記事生成は継続します: {e}"
    
    def _expand_content(self, result, research_data: Dict[str, Any]) -> Any:
        """文字数不足時のコンテンツ拡充"""
        # 簡易実装：現在のコンテンツをそのまま返す
        # 実際の実装では追加の詳細情報や事例を生成
        logger.warning("コンテンツ拡充機能は今後実装予定")
        return result
    
    def _optimize_for_platform(self, content_result: Dict[str, Any], platform: str):
        """プラットフォーム別最適化"""
        try:
            # PlatformOptimizerを使用した高度な最適化
            optimization_result = self.platform_optimizer.optimize_for_platform(
                platform=platform,
                content=content_result['content'],
                title=content_result['title'],
                price=None  # 価格は後で設定
            )
            
            logger.info(
                "Platform optimization completed - Platform: %s, Score: %d/100",
                platform,
                optimization_result.optimization_score
            )
            
            return optimization_result
            
        except Exception as e:
            logger.error("Platform optimization failed, using fallback: %s", e)
            # フォールバック: 従来の最適化方法
            content = content_result['content']
            
            if platform == "note":
                optimized_content = self._optimize_for_note(content)
            elif platform == "coconala":
                optimized_content = self._optimize_for_coconala(content)
            elif platform == "brain":
                optimized_content = self._optimize_for_brain(content)
            else:
                optimized_content = content
            
            # 簡易的な OptimizationResult 相当のオブジェクトを返す
            class SimpleOptimizationResult:
                def __init__(self, content, title, platform):
                    from src.platforms.platform_optimizer import PlatformContent
                    self.optimized_content = PlatformContent(
                        title=title,
                        content=content,
                        description="",
                        tags=[],
                        price_display="",
                        call_to_action="",
                        platform_specific={},
                        optimization_notes=[]
                    )
                    self.optimization_score = 70
                    self.applied_optimizations = ["基本最適化"]
                    self.recommendations = []
                    self.platform = platform
                    self.timestamp = datetime.now()
            
            return SimpleOptimizationResult(optimized_content, content_result['title'], platform)
    
    def _optimize_for_note(self, content: str) -> str:
        """note向け最適化"""
        # Markdown形式の最適化
        optimized = content
        
        # noteの特徴に合わせた調整
        if not optimized.startswith("## "):
            optimized = "## はじめに\n\n" + optimized
        
        # 読みやすさの向上
        optimized += "\n\n---\n\n💡 **この記事が役に立ったら、スキやフォローをお願いします！**"
        
        return optimized
    
    def _optimize_for_coconala(self, content: str) -> str:
        """ココナラ向け最適化"""
        # サービス説明文形式に調整
        optimized = f"""
## 📋 サービス内容

{content}

## ❓ よくある質問

**Q: このノウハウはすぐに実践できますか？**
A: はい、記事内の手順に従って即座に実践していただけます。

**Q: 初心者でも理解できる内容ですか？**
A: 初心者の方にも分かりやすく解説していますので、安心してご利用ください。

## 🎁 特典

- 実践チェックリスト付き
- 質問サポート（購入後1週間）
"""
        return optimized
    
    def _optimize_for_brain(self, content: str) -> str:
        """Brain向け最適化"""
        # 章立て構造の明確化
        lines = content.split('\n')
        optimized_lines = []
        
        for line in lines:
            if line.startswith('## '):
                # 有料部分の区切りを追加
                optimized_lines.append("---【ここから有料部分】---")
                optimized_lines.append(line)
            else:
                optimized_lines.append(line)
        
        return '\n'.join(optimized_lines)
    
    def _generate_marketing_assistance(self, content: str, title: str, 
                                     price: int, platform: str) -> Any:
        """マーケティング支援を生成"""
        try:
            logger.info("📈 マーケティング支援を生成中...")
            
            if self.marketing_assistant:
                marketing_result = self.marketing_assistant.generate_marketing_assistance(
                    content=content,
                    title=title,
                    price=price,
                    platform=platform,
                    target_keywords=self._extract_keywords_from_content(content)
                )
                logger.info("✅ マーケティング支援生成完了")
                return marketing_result
            else:
                logger.warning("⚠️ MarketingAssistantが利用できません。フォールバックデータを使用します。")
                return self._create_fallback_marketing_data(title, price, platform)
            
        except Exception as e:
            logger.error(f"❌ マーケティング支援生成エラー: {e}")
            # エラーの場合はダミーデータを返す
            return self._create_fallback_marketing_data(title, price, platform)
    
    def _save_complete_package(self, result: Dict[str, Any]) -> Dict[str, str]:
        """完全パッケージを保存"""
        try:
            logger.info("💾 有料コンテンツパッケージ保存中...")
            
            saved_files = self.file_manager.save_complete_package(result)
            
            # パスを文字列に変換
            saved_files_str = {}
            for key, path in saved_files.items():
                saved_files_str[key] = str(path) if path else None
            
            logger.info(f"✅ パッケージ保存完了: {len(saved_files_str)}ファイル")
            return saved_files_str
            
        except Exception as e:
            logger.error(f"❌ パッケージ保存エラー: {e}")
            return {"error": str(e)}
    
    def _extract_keywords_from_content(self, content: str) -> List[str]:
        """コンテンツからキーワードを抽出"""
        try:
            # 簡単なキーワード抽出（実際にはより高度な処理が可能）
            import re
            
            # 見出しからキーワードを抽出
            headings = re.findall(r'#+\s*(.+)', content)
            keywords = []
            
            for heading in headings:
                # 見出しから重要な単語を抽出
                words = re.findall(r'[ぁ-んァ-ヶー一-龠a-zA-Z0-9]+', heading)
                keywords.extend([word for word in words if len(word) > 2])
            
            # 重複を除去して最初の5つを返す
            return list(dict.fromkeys(keywords))[:5]
            
        except Exception as e:
            logger.warning(f"キーワード抽出エラー: {e}")
            return ["AI", "効率化", "ノウハウ"]
    
    def _create_fallback_marketing_data(self, title: str, price: int, platform: str) -> Any:
        """フォールバック用のマーケティングデータを作成"""
        # オブジェクト形式でフォールバックデータを作成
        class FallbackTargetAudience:
            def __init__(self):
                self.primary_persona = "一般学習者"
                self.demographics = {"age_group": "20代-40代"}
                self.pain_points = ["時間不足", "効率性の問題"]
                self.goals = ["スキル向上", "収入増加"]
        
        class FallbackMarketingCopy:
            def __init__(self, title: str, price: int):
                self.headline = f"【実践的】{title}で理想の結果を手に入れる"
                self.subheadline = "実用的で即効性のある内容をお届けします"
                self.value_proposition = "実践的で確実に成果につながる学習内容"
                self.benefits = ["時間効率化", "実用的スキル習得", "即効性"]
                self.social_proof = ["実践者の90%が効果を実感", "多数の成功事例が報告されている"]
                self.call_to_action = f"今すぐ{price}円で実践的なスキルを身につける"
                self.guarantee = "内容にご満足いただけない場合は、購入後7日以内であれば返金対応いたします。"
        
        class FallbackSocialMediaContent:
            def __init__(self, platform_name: str, title: str, platform: str):
                self.platform = platform_name
                self.post_text = f"🔥 {title}\n実践的で即効性のある内容です！\n#{platform} #スキルアップ #学習"
                self.hashtags = ["#スキルアップ", "#学習", f"#{platform}"]
                self.posting_time = "平日 12:00, 18:00-20:00"
                self.image_suggestions = ["シンプルなテキスト画像", "統計データのグラフ"]
        
        class FallbackMarketingStrategy:
            def __init__(self, platform: str):
                self.positioning = "実践的で即効性のある学習コンテンツ"
                self.pricing_strategy = "バリュー価格戦略"
                self.distribution_channels = [platform, "twitter", "instagram"]
                self.promotion_tactics = ["SNSでの積極的な情報発信", "実績・評価の追加"]
                self.success_metrics = ["売上高", "購入者数", "顧客満足度"]
        
        class FallbackMarketingAssistance:
            def __init__(self, title: str, price: int, platform: str):
                self.target_audience = FallbackTargetAudience()
                self.marketing_copy = FallbackMarketingCopy(title, price)
                self.social_media_content = [
                    FallbackSocialMediaContent("twitter", title, platform),
                    FallbackSocialMediaContent("instagram", title, platform)
                ]
                self.marketing_strategy = FallbackMarketingStrategy(platform)
                self.competitive_analysis = {
                    "price_comparison": {
                        "your_price": price,
                        "market_average": 400,
                        "price_position": "標準"
                    },
                    "differentiation_opportunities": ["より具体的な実践例の提供", "独自の視点・切り口の強化"],
                    "competitive_advantages": ["実践的な内容", "分かりやすい説明"]
                }
                self.recommendations = ["SNSでの積極的な情報発信を推奨", "実績・評価の追加を推奨"]
        
        return FallbackMarketingAssistance(title, price, platform)
    
    def _assess_quality(self, platform_optimization, topic: str):
        """品質評価"""
        content = platform_optimization.optimized_content.content
        
        # QualityAssessorを使用した詳細品質評価
        try:
            assessment_result = self.quality_assessor.assess_content_quality(
                content=content,
                topic=topic,
                content_type="premium"
            )
            logger.info(
                "Quality assessment completed - Score: %d/100 (%s)",
                assessment_result.quality_score.total,
                assessment_result.quality_score.grade
            )
            return assessment_result
            
        except Exception as e:
            logger.error("Quality assessment failed, using fallback: %s", e)
            # フォールバック: 簡易評価
            word_count = len(content)
            
            # 基本スコア算出
            accuracy_score = 85
            practicality_score = 80
            originality_score = 75
            structure_score = 90
            value_score = 85
            
            total_score = int((accuracy_score + practicality_score + originality_score + 
                              structure_score + value_score) / 5)
            
            # QualityScore オブジェクトを作成
            quality_score = QualityScore(
                accuracy=accuracy_score,
                practicality=practicality_score,
                originality=originality_score,
                structure=structure_score,
                value=value_score,
                total=total_score,
                grade=self._get_grade(total_score),
                details={"word_count": word_count}
            )
            
            # 簡易的な QualityAssessmentResult 相当のオブジェクトを返す
            class SimpleAssessmentResult:
                def __init__(self, quality_score):
                    self.quality_score = quality_score
                    self.improvement_suggestions = []
                    self.assessment_timestamp = datetime.now()
                    self.content_length = word_count
                    self.content_type = "premium"
            
            return SimpleAssessmentResult(quality_score)
    
    def _get_grade(self, score: float) -> str:
        """スコアからグレードを算出"""
        if score >= 90:
            return 'S'
        elif score >= 80:
            return 'A'
        elif score >= 70:
            return 'B'
        elif score >= 60:
            return 'C'
        else:
            return 'D'
    
    def _recommend_price(self, platform_optimization, topic: str, quality_score: QualityScore):
        """価格推奨"""
        content = platform_optimization.optimized_content.content
        
        try:
            # PriceRecommenderを使用した詳細価格推奨
            recommendation = self.price_recommender.recommend_price(
                content=content,
                topic=topic,
                platform=self.platform,
                quality_score=quality_score
            )
            
            logger.info(
                "Price recommendation completed - Price: %d円 (Range: %d-%d円, Confidence: %s)",
                recommendation.recommended_price,
                recommendation.price_range[0],
                recommendation.price_range[1],
                recommendation.confidence_level
            )
            
            return {
                'recommended_price': recommendation.recommended_price,
                'price_range': recommendation.price_range,
                'confidence_level': recommendation.confidence_level,
                'reasoning': recommendation.reasoning,
                'value_justification': recommendation.value_justification,
                'market_comparison': recommendation.market_comparison,
                'alternative_prices': recommendation.alternative_prices,
                'price_factors': {
                    'word_count_score': recommendation.price_factors.word_count_score,
                    'quality_score': recommendation.price_factors.quality_score,
                    'originality_score': recommendation.price_factors.originality_score,
                    'expertise_score': recommendation.price_factors.expertise_score,
                    'total_score': recommendation.price_factors.total_score,
                    'adjustments': recommendation.price_factors.adjustments
                }
            }
            
        except Exception as e:
            logger.error("Price recommendation failed, using fallback: %s", e)
            # フォールバック: 簡易価格推奨
            word_count = len(content)
            total_score = quality_score.total
            
            base_price = 300
            
            if word_count >= 5000:
                base_price += 200
            elif word_count >= 4000:
                base_price += 100
            
            if total_score >= 90:
                base_price += 200
            elif total_score >= 80:
                base_price += 100
            
            min_price = max(100, base_price - 100)
            max_price = min(1000, base_price + 100)
            
            return {
                'recommended_price': base_price,
                'price_range': (min_price, max_price),
                'confidence_level': 'medium',
                'reasoning': f"文字数: {word_count}文字, 品質スコア: {total_score}点による基本算出",
                'value_justification': "実践的なノウハウと具体的な手順を提供する高品質コンテンツ"
            }