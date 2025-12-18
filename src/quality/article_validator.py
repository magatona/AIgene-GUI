#!/usr/bin/env python3
"""
Article Quality Validator
記事品質検証器
"""

import asyncio
import time
import re
from typing import Dict, Any, Optional
import logging

from .base_validator import BaseQualityValidator, QualityValidationResult
from ..generators.base.article_generator import ArticleResult

logger = logging.getLogger(__name__)

class ArticleQualityValidator(BaseQualityValidator):
    """記事品質検証器"""
    
    def __init__(self, 
                 quality_threshold: float = 0.7,
                 min_word_count: int = 1500,
                 optimal_word_count: int = 2500,
                 enable_detailed_analysis: bool = True):
        """
        初期化
        
        Args:
            quality_threshold: 品質閾値
            min_word_count: 最小文字数
            optimal_word_count: 最適文字数
            enable_detailed_analysis: 詳細分析を有効にするか
        """
        super().__init__(quality_threshold, enable_detailed_analysis)
        
        self.min_word_count = min_word_count
        self.optimal_word_count = optimal_word_count
        self.version = "1.0.0"
        
        # 品質評価の重み
        self.quality_weights = {
            'content_length': 0.15,
            'structure_quality': 0.20,
            'language_quality': 0.20,
            'technical_accuracy': 0.15,
            'seo_optimization': 0.10,
            'readability': 0.10,
            'completeness': 0.10
        }
        
        logger.info(f"📝 記事品質検証器を初期化しました (最小文字数: {min_word_count})")
    
    async def validate(self, 
                      content: ArticleResult, 
                      query: Optional[str] = None,
                      **kwargs) -> QualityValidationResult:
        """
        記事品質の検証
        
        Args:
            content: 検証対象の記事結果
            query: 元の検索クエリ
            **kwargs: 追加パラメータ
            
        Returns:
            QualityValidationResult: 検証結果
        """
        start_time = time.time()
        
        try:
            # 基本結果オブジェクトの作成
            result = self._create_base_result(
                provider=getattr(content, 'model_used', 'unknown'),
                content_type='article'
            )
            
            # 基本要件チェック
            if not self._validate_basic_requirements(content, result):
                result.success = False
                result.processing_time = time.time() - start_time
                return result
            
            # ArticleResultの検証
            if not isinstance(content, ArticleResult):
                result.add_error("ArticleResult オブジェクトが必要です")
                result.success = False
                result.processing_time = time.time() - start_time
                return result
            
            if not content.success:
                result.add_error(f"記事生成が失敗しています: {content.error}")
                result.success = False
                result.processing_time = time.time() - start_time
                return result
            
            article_content = content.content or ""
            article_title = content.title or ""
            
            # 各品質指標の評価
            await self._evaluate_content_length(article_content, result)
            await self._evaluate_structure_quality(article_content, article_title, result)
            await self._evaluate_language_quality(article_content, result)
            await self._evaluate_technical_accuracy(article_content, result)
            await self._evaluate_seo_optimization(article_content, article_title, query, result)
            await self._evaluate_readability(article_content, result)
            await self._evaluate_completeness(article_content, article_title, query, result)
            
            # 総合スコアの計算
            result.overall_score = self._calculate_overall_score(result)
            
            # 改善提案の生成
            self._generate_improvement_suggestions(result)
            
            # 詳細分析（オプション）
            if self.enable_detailed_analysis:
                await self._perform_detailed_analysis(article_content, result)
            
            # メタデータの追加
            result.validation_details.update({
                'word_count': len(article_content),
                'character_count': len(article_content),
                'title_length': len(article_title),
                'original_quality_score': getattr(content, 'quality_score', 0.0),
                'generation_cost': getattr(content, 'cost', 0.0),
                'generation_time': getattr(content, 'processing_time', 0.0),
                'tokens_used': getattr(content, 'tokens_used', 0)
            })
            
            result.processing_time = time.time() - start_time
            
            logger.info(f"✅ 記事品質検証完了 (スコア: {result.overall_score:.2f})")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ 記事品質検証エラー: {e}")
            
            result = self._create_base_result("unknown", "article")
            result.success = False
            result.add_error(f"検証処理エラー: {str(e)}")
            result.processing_time = time.time() - start_time
            
            return result
    
    async def _evaluate_content_length(self, content: str, result: QualityValidationResult):
        """コンテンツ長の評価"""
        word_count = len(content)
        
        # 長さスコアの計算
        length_score = self._calculate_length_score(
            content, self.min_word_count, self.optimal_word_count
        )
        
        result.add_score('content_length', length_score, self.quality_weights['content_length'])
        
        # 警告とアドバイス
        if word_count < self.min_word_count:
            result.add_warning(f"記事が短すぎます ({word_count}文字 < {self.min_word_count}文字)")
            result.add_suggestion("記事の内容をより詳細に展開してください")
        elif word_count > self.optimal_word_count * 1.5:
            result.add_warning(f"記事が長すぎる可能性があります ({word_count}文字)")
            result.add_suggestion("冗長な部分を削除して簡潔にしてください")
        
        result.quality_indicators['word_count'] = word_count
        result.quality_indicators['length_adequacy'] = 'adequate' if length_score > 0.7 else 'inadequate'
    
    async def _evaluate_structure_quality(self, content: str, title: str, result: QualityValidationResult):
        """構造品質の評価"""
        structure_analysis = self._analyze_structure(content)
        
        # 構造スコアの計算
        structure_score = 0.0
        
        # 見出しの評価
        heading_count = structure_analysis['heading_count']
        if heading_count >= 3:
            structure_score += 0.3
        elif heading_count >= 2:
            structure_score += 0.2
        elif heading_count >= 1:
            structure_score += 0.1
        
        # 段落の評価
        paragraph_count = structure_analysis['paragraph_count']
        if paragraph_count >= 5:
            structure_score += 0.3
        elif paragraph_count >= 3:
            structure_score += 0.2
        elif paragraph_count >= 2:
            structure_score += 0.1
        
        # 平均段落長の評価
        avg_paragraph_length = structure_analysis['average_paragraph_length']
        if 100 <= avg_paragraph_length <= 300:
            structure_score += 0.2
        elif 50 <= avg_paragraph_length <= 400:
            structure_score += 0.1
        
        # タイトルの評価
        if title and len(title.strip()) > 0:
            structure_score += 0.2
            if 20 <= len(title) <= 60:
                structure_score += 0.1
        
        structure_score = min(1.0, structure_score)
        
        result.add_score('structure_quality', structure_score, self.quality_weights['structure_quality'])
        
        # 構造に関する提案
        if heading_count < 3:
            result.add_suggestion("見出しを増やして記事の構造を明確にしてください")
        
        if paragraph_count < 3:
            result.add_suggestion("段落を増やして内容を整理してください")
        
        if not title or len(title.strip()) == 0:
            result.add_warning("記事にタイトルがありません")
        
        result.quality_indicators.update({
            'heading_count': heading_count,
            'paragraph_count': paragraph_count,
            'average_paragraph_length': avg_paragraph_length,
            'title_present': bool(title and title.strip())
        })
    
    async def _evaluate_language_quality(self, content: str, result: QualityValidationResult):
        """言語品質の評価"""
        language_analysis = self._detect_language_quality(content)
        
        # 言語品質スコアの計算
        readability_score = language_analysis['readability_score']
        vocabulary_diversity = language_analysis['vocabulary_diversity']
        
        # 総合言語品質スコア
        language_score = (readability_score * 0.6 + vocabulary_diversity * 0.4)
        
        result.add_score('language_quality', language_score, self.quality_weights['language_quality'])
        
        # 言語品質に関する提案
        if readability_score < 0.6:
            result.add_suggestion("文章の読みやすさを向上させてください")
        
        if vocabulary_diversity < 0.3:
            result.add_suggestion("語彙の多様性を高めてください")
        
        result.quality_indicators.update({
            'readability_score': readability_score,
            'vocabulary_diversity': vocabulary_diversity,
            'sentence_count': language_analysis['sentence_count'],
            'average_sentence_length': language_analysis['average_sentence_length']
        })
    
    async def _evaluate_technical_accuracy(self, content: str, result: QualityValidationResult):
        """技術的正確性の評価"""
        technical_analysis = self._check_technical_accuracy(content)
        
        expertise_score = technical_analysis['expertise_score']
        technical_density = technical_analysis['technical_density']
        
        result.add_score('technical_accuracy', expertise_score, self.quality_weights['technical_accuracy'])
        
        # 技術的内容に関する提案
        if technical_density < 0.1:
            result.add_suggestion("技術的な内容をより詳しく説明してください")
        elif technical_density > 0.8:
            result.add_suggestion("技術用語の説明を追加して理解しやすくしてください")
        
        result.quality_indicators.update({
            'technical_density': technical_density,
            'technical_terms_count': technical_analysis['technical_term_count'],
            'technical_terms_found': technical_analysis['technical_terms_found']
        })
    
    async def _evaluate_seo_optimization(self, content: str, title: str, query: Optional[str], result: QualityValidationResult):
        """SEO最適化の評価"""
        seo_score = 0.0
        
        # タイトルのSEO評価
        if title:
            if 20 <= len(title) <= 60:
                seo_score += 0.3
            elif 10 <= len(title) <= 80:
                seo_score += 0.2
            
            # クエリキーワードがタイトルに含まれているか
            if query and any(keyword.lower() in title.lower() for keyword in query.split()):
                seo_score += 0.2
        
        # コンテンツのSEO評価
        if query:
            query_keywords = query.lower().split()
            content_lower = content.lower()
            
            # キーワード密度の評価
            keyword_mentions = sum(content_lower.count(keyword) for keyword in query_keywords)
            content_words = len(content.split())
            keyword_density = keyword_mentions / content_words if content_words > 0 else 0
            
            if 0.01 <= keyword_density <= 0.03:  # 1-3%が理想的
                seo_score += 0.3
            elif 0.005 <= keyword_density <= 0.05:
                seo_score += 0.2
            elif keyword_density > 0:
                seo_score += 0.1
        
        # 見出しの最適化
        headings = re.findall(r'^#+\s+(.+)$', content, re.MULTILINE)
        if headings:
            seo_score += 0.2
            
            # 見出しにキーワードが含まれているか
            if query:
                query_keywords = query.lower().split()
                heading_with_keywords = any(
                    any(keyword in heading.lower() for keyword in query_keywords)
                    for heading in headings
                )
                if heading_with_keywords:
                    seo_score += 0.1
        
        seo_score = min(1.0, seo_score)
        
        result.add_score('seo_optimization', seo_score, self.quality_weights['seo_optimization'])
        
        # SEOに関する提案
        if not title or len(title) < 20:
            result.add_suggestion("SEO効果を高めるためにタイトルを最適化してください")
        
        if query and seo_score < 0.5:
            result.add_suggestion("検索キーワードをより効果的に記事に組み込んでください")
        
        result.quality_indicators.update({
            'seo_score': seo_score,
            'title_seo_optimized': bool(title and 20 <= len(title) <= 60),
            'has_headings': len(headings) > 0,
            'keyword_density': keyword_density if query else 0
        })
    
    async def _evaluate_readability(self, content: str, result: QualityValidationResult):
        """読みやすさの評価"""
        # 簡易的な読みやすさ指標
        sentences = [s.strip() for s in content.split('。') if s.strip()]
        words = content.split()
        
        if not sentences or not words:
            readability_score = 0.0
        else:
            # 平均文長（文字数）
            avg_sentence_length = sum(len(s) for s in sentences) / len(sentences)
            
            # 読みやすさスコア（簡易版）
            # 理想的な文長は30-50文字程度
            if 30 <= avg_sentence_length <= 50:
                readability_score = 1.0
            elif 20 <= avg_sentence_length <= 70:
                readability_score = 0.8
            elif 15 <= avg_sentence_length <= 100:
                readability_score = 0.6
            else:
                readability_score = 0.4
        
        result.add_score('readability', readability_score, self.quality_weights['readability'])
        
        # 読みやすさに関する提案
        if readability_score < 0.6:
            if avg_sentence_length > 70:
                result.add_suggestion("文章を短くして読みやすくしてください")
            elif avg_sentence_length < 20:
                result.add_suggestion("文章をもう少し詳しく書いてください")
        
        result.quality_indicators.update({
            'readability_score': readability_score,
            'sentence_count': len(sentences),
            'average_sentence_length': avg_sentence_length if sentences else 0
        })
    
    async def _evaluate_completeness(self, content: str, title: str, query: Optional[str], result: QualityValidationResult):
        """完全性の評価"""
        completeness_score = 0.0
        
        # 基本要素の存在確認
        has_title = bool(title and title.strip())
        has_introduction = bool(re.search(r'(はじめに|概要|導入|について)', content, re.IGNORECASE))
        has_conclusion = bool(re.search(r'(まとめ|結論|終わりに|最後に)', content, re.IGNORECASE))
        has_examples = bool(re.search(r'(例|サンプル|事例|具体的)', content, re.IGNORECASE))
        
        # スコア計算
        if has_title:
            completeness_score += 0.25
        if has_introduction:
            completeness_score += 0.25
        if has_conclusion:
            completeness_score += 0.25
        if has_examples:
            completeness_score += 0.25
        
        result.add_score('completeness', completeness_score, self.quality_weights['completeness'])
        
        # 完全性に関する提案
        if not has_introduction:
            result.add_suggestion("記事に導入部分を追加してください")
        
        if not has_conclusion:
            result.add_suggestion("記事にまとめや結論を追加してください")
        
        if not has_examples:
            result.add_suggestion("具体例や事例を追加して理解しやすくしてください")
        
        result.quality_indicators.update({
            'has_title': has_title,
            'has_introduction': has_introduction,
            'has_conclusion': has_conclusion,
            'has_examples': has_examples,
            'completeness_elements': sum([has_title, has_introduction, has_conclusion, has_examples])
        })
    
    def _calculate_overall_score(self, result: QualityValidationResult) -> float:
        """総合スコアの計算"""
        if not result.scores:
            return 0.0
        
        weighted_score = 0.0
        total_weight = 0.0
        
        for metric, score in result.scores.items():
            weight = self.quality_weights.get(metric, 1.0)
            weighted_score += score * weight
            total_weight += weight
        
        return weighted_score / total_weight if total_weight > 0 else 0.0
    
    def _generate_improvement_suggestions(self, result: QualityValidationResult):
        """改善提案の生成"""
        # スコアが低い項目に対する具体的な提案
        for metric, score in result.scores.items():
            if score < 0.6:
                if metric == 'content_length':
                    result.add_suggestion("記事の長さを適切にしてください（1500-2500文字程度）")
                elif metric == 'structure_quality':
                    result.add_suggestion("見出しと段落を使って記事の構造を改善してください")
                elif metric == 'language_quality':
                    result.add_suggestion("文章の表現力と語彙の多様性を向上させてください")
                elif metric == 'technical_accuracy':
                    result.add_suggestion("技術的な内容の正確性と詳細度を向上させてください")
                elif metric == 'seo_optimization':
                    result.add_suggestion("SEO効果を高めるためにキーワードの使用を最適化してください")
                elif metric == 'readability':
                    result.add_suggestion("文章の読みやすさを向上させてください")
                elif metric == 'completeness':
                    result.add_suggestion("記事の完全性を高めるために不足している要素を追加してください")
    
    async def _perform_detailed_analysis(self, content: str, result: QualityValidationResult):
        """詳細分析の実行"""
        # 詳細な言語分析
        detailed_analysis = {
            'character_distribution': self._analyze_character_distribution(content),
            'sentence_variety': self._analyze_sentence_variety(content),
            'content_flow': self._analyze_content_flow(content),
            'technical_depth': self._analyze_technical_depth(content)
        }
        
        result.validation_details['detailed_analysis'] = detailed_analysis
    
    def _analyze_character_distribution(self, content: str) -> Dict[str, Any]:
        """文字分布の分析"""
        total_chars = len(content)
        if total_chars == 0:
            return {}
        
        hiragana_count = len(re.findall(r'[ひらがな]', content))
        katakana_count = len(re.findall(r'[カタカナ]', content))
        kanji_count = len(re.findall(r'[一-龯]', content))
        ascii_count = len(re.findall(r'[a-zA-Z0-9]', content))
        
        return {
            'hiragana_ratio': hiragana_count / total_chars,
            'katakana_ratio': katakana_count / total_chars,
            'kanji_ratio': kanji_count / total_chars,
            'ascii_ratio': ascii_count / total_chars
        }
    
    def _analyze_sentence_variety(self, content: str) -> Dict[str, Any]:
        """文の多様性分析"""
        sentences = [s.strip() for s in content.split('。') if s.strip()]
        
        if not sentences:
            return {}
        
        sentence_lengths = [len(s) for s in sentences]
        
        return {
            'sentence_count': len(sentences),
            'min_sentence_length': min(sentence_lengths),
            'max_sentence_length': max(sentence_lengths),
            'sentence_length_variance': sum((l - sum(sentence_lengths) / len(sentence_lengths)) ** 2 for l in sentence_lengths) / len(sentence_lengths)
        }
    
    def _analyze_content_flow(self, content: str) -> Dict[str, Any]:
        """コンテンツフローの分析"""
        paragraphs = [p.strip() for p in content.split('\n\n') if p.strip()]
        
        if not paragraphs:
            return {}
        
        # 段落間の長さの一貫性
        paragraph_lengths = [len(p) for p in paragraphs]
        avg_length = sum(paragraph_lengths) / len(paragraph_lengths)
        length_consistency = 1.0 - (max(paragraph_lengths) - min(paragraph_lengths)) / avg_length if avg_length > 0 else 0
        
        return {
            'paragraph_count': len(paragraphs),
            'average_paragraph_length': avg_length,
            'paragraph_length_consistency': max(0.0, min(1.0, length_consistency))
        }
    
    def _analyze_technical_depth(self, content: str) -> Dict[str, Any]:
        """技術的深度の分析"""
        # 技術レベルの指標
        beginner_terms = ['基本', '簡単', '初心者', '入門', 'とは']
        intermediate_terms = ['応用', '実装', '設計', '最適化', 'パフォーマンス']
        advanced_terms = ['アーキテクチャ', 'スケーラビリティ', 'アルゴリズム', '分散', 'マイクロサービス']
        
        beginner_count = sum(1 for term in beginner_terms if term in content)
        intermediate_count = sum(1 for term in intermediate_terms if term in content)
        advanced_count = sum(1 for term in advanced_terms if term in content)
        
        total_technical_terms = beginner_count + intermediate_count + advanced_count
        
        if total_technical_terms == 0:
            technical_level = 'basic'
        elif advanced_count > intermediate_count and advanced_count > beginner_count:
            technical_level = 'advanced'
        elif intermediate_count > beginner_count:
            technical_level = 'intermediate'
        else:
            technical_level = 'beginner'
        
        return {
            'technical_level': technical_level,
            'beginner_terms_count': beginner_count,
            'intermediate_terms_count': intermediate_count,
            'advanced_terms_count': advanced_count,
            'technical_depth_score': min(1.0, (intermediate_count * 0.5 + advanced_count * 1.0) / 10)
        }