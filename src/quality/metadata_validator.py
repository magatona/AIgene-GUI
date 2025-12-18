#!/usr/bin/env python3
"""
Metadata Quality Validator
メタデータ品質検証器
"""

import asyncio
import time
import re
from typing import Dict, Any, Optional, List
import logging

from .base_validator import BaseQualityValidator, QualityValidationResult
from ..generators.base.metadata_generator import MetadataGenerationResult

logger = logging.getLogger(__name__)

class MetadataQualityValidator(BaseQualityValidator):
    """メタデータ品質検証器"""
    
    def __init__(self, 
                 quality_threshold: float = 0.7,
                 enable_detailed_analysis: bool = True):
        """
        初期化
        
        Args:
            quality_threshold: 品質閾値
            enable_detailed_analysis: 詳細分析を有効にするか
        """
        super().__init__(quality_threshold, enable_detailed_analysis)
        
        self.version = "1.0.0"
        
        # 品質評価の重み
        self.quality_weights = {
            'title_optimization': 0.25,
            'description_quality': 0.25,
            'keyword_relevance': 0.20,
            'category_accuracy': 0.10,
            'tag_effectiveness': 0.10,
            'seo_compliance': 0.10
        }
        
        # SEO基準
        self.seo_standards = {
            'title_min_length': 20,
            'title_max_length': 60,
            'description_min_length': 120,
            'description_max_length': 160,
            'min_keywords': 3,
            'max_keywords': 10,
            'min_categories': 1,
            'max_categories': 5,
            'min_tags': 3,
            'max_tags': 10
        }
        
        logger.info(f"🏷️ メタデータ品質検証器を初期化しました")
    
    async def validate(self, 
                      content: MetadataGenerationResult, 
                      original_title: Optional[str] = None,
                      original_content: Optional[str] = None,
                      **kwargs) -> QualityValidationResult:
        """
        メタデータ品質の検証
        
        Args:
            content: 検証対象のメタデータ結果
            original_title: 元の記事タイトル
            original_content: 元の記事内容
            **kwargs: 追加パラメータ
            
        Returns:
            QualityValidationResult: 検証結果
        """
        start_time = time.time()
        
        try:
            # 基本結果オブジェクトの作成
            result = self._create_base_result(
                provider=getattr(content, 'model_used', 'unknown'),
                content_type='metadata'
            )
            
            # 基本要件チェック
            if not self._validate_basic_requirements(content, result):
                result.success = False
                result.processing_time = time.time() - start_time
                return result
            
            # MetadataGenerationResultの検証
            if not isinstance(content, MetadataGenerationResult):
                result.add_error("MetadataGenerationResult オブジェクトが必要です")
                result.success = False
                result.processing_time = time.time() - start_time
                return result
            
            if not content.success:
                result.add_error(f"メタデータ生成が失敗しています: {content.error}")
                result.success = False
                result.processing_time = time.time() - start_time
                return result
            
            # 各品質指標の評価
            await self._evaluate_title_optimization(content, original_title, result)
            await self._evaluate_description_quality(content, original_content, result)
            await self._evaluate_keyword_relevance(content, original_content, result)
            await self._evaluate_category_accuracy(content, original_content, result)
            await self._evaluate_tag_effectiveness(content, original_content, result)
            await self._evaluate_seo_compliance(content, result)
            
            # 総合スコアの計算
            result.overall_score = self._calculate_overall_score(result)
            
            # 改善提案の生成
            self._generate_improvement_suggestions(content, result)
            
            # 詳細分析（オプション）
            if self.enable_detailed_analysis:
                await self._perform_detailed_analysis(content, original_content, result)
            
            # メタデータの追加
            result.validation_details.update({
                'seo_title_length': len(content.seo_title or ''),
                'meta_description_length': len(content.meta_description or ''),
                'keywords_count': len(content.keywords or []),
                'categories_count': len(content.categories or []),
                'tags_count': len(content.tags or []),
                'generation_cost': getattr(content, 'cost', 0.0),
                'generation_time': getattr(content, 'processing_time', 0.0),
                'tokens_used': getattr(content, 'tokens_used', 0)
            })
            
            result.processing_time = time.time() - start_time
            
            logger.info(f"✅ メタデータ品質検証完了 (スコア: {result.overall_score:.2f})")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ メタデータ品質検証エラー: {e}")
            
            result = self._create_base_result("unknown", "metadata")
            result.success = False
            result.add_error(f"検証処理エラー: {str(e)}")
            result.processing_time = time.time() - start_time
            
            return result
    
    async def _evaluate_title_optimization(self, 
                                         content: MetadataGenerationResult, 
                                         original_title: Optional[str], 
                                         result: QualityValidationResult):
        """タイトル最適化の評価"""
        seo_title = content.seo_title or ""
        title_score = 0.0
        
        # 長さの評価
        title_length = len(seo_title)
        if self.seo_standards['title_min_length'] <= title_length <= self.seo_standards['title_max_length']:
            title_score += 0.4
        elif title_length > 0:
            # 長さが基準外でも部分点
            if title_length < self.seo_standards['title_min_length']:
                title_score += 0.2 * (title_length / self.seo_standards['title_min_length'])
            else:
                title_score += 0.2
        
        # 内容の評価
        if seo_title:
            # キーワードの含有
            keywords = content.keywords or []
            if keywords:
                keyword_in_title = any(keyword.lower() in seo_title.lower() for keyword in keywords[:3])
                if keyword_in_title:
                    title_score += 0.3
            
            # 魅力的な表現の検出
            engaging_words = ['最新', '完全', '究極', '効果的', '簡単', '詳細', '実践的', '必見']
            has_engaging_words = any(word in seo_title for word in engaging_words)
            if has_engaging_words:
                title_score += 0.2
            
            # 数字や年度の含有
            has_numbers = bool(re.search(r'\d+', seo_title))
            if has_numbers:
                title_score += 0.1
        
        title_score = min(1.0, title_score)
        
        result.add_score('title_optimization', title_score, self.quality_weights['title_optimization'])
        
        # タイトルに関する提案
        if title_length < self.seo_standards['title_min_length']:
            result.add_warning(f"SEOタイトルが短すぎます ({title_length}文字 < {self.seo_standards['title_min_length']}文字)")
            result.add_suggestion("SEOタイトルをより詳細で魅力的にしてください")
        elif title_length > self.seo_standards['title_max_length']:
            result.add_warning(f"SEOタイトルが長すぎます ({title_length}文字 > {self.seo_standards['title_max_length']}文字)")
            result.add_suggestion("SEOタイトルを短縮してください")
        
        if not seo_title:
            result.add_error("SEOタイトルが設定されていません")
        
        result.quality_indicators.update({
            'title_length': title_length,
            'title_length_optimal': self.seo_standards['title_min_length'] <= title_length <= self.seo_standards['title_max_length'],
            'title_has_keywords': any(keyword.lower() in seo_title.lower() for keyword in (content.keywords or [])),
            'title_engaging': any(word in seo_title for word in ['最新', '完全', '究極', '効果的'])
        })
    
    async def _evaluate_description_quality(self, 
                                           content: MetadataGenerationResult, 
                                           original_content: Optional[str], 
                                           result: QualityValidationResult):
        """メタ説明品質の評価"""
        meta_description = content.meta_description or ""
        description_score = 0.0
        
        # 長さの評価
        desc_length = len(meta_description)
        if self.seo_standards['description_min_length'] <= desc_length <= self.seo_standards['description_max_length']:
            description_score += 0.4
        elif desc_length > 0:
            # 長さが基準外でも部分点
            if desc_length < self.seo_standards['description_min_length']:
                description_score += 0.2 * (desc_length / self.seo_standards['description_min_length'])
            else:
                description_score += 0.2
        
        # 内容の評価
        if meta_description:
            # キーワードの含有
            keywords = content.keywords or []
            if keywords:
                keywords_in_desc = sum(1 for keyword in keywords[:5] if keyword.lower() in meta_description.lower())
                description_score += min(0.3, keywords_in_desc * 0.1)
            
            # 行動を促す表現
            cta_words = ['詳しく', '解説', '紹介', '説明', '学ぶ', '理解', '活用', '実践']
            has_cta = any(word in meta_description for word in cta_words)
            if has_cta:
                description_score += 0.2
            
            # 具体性の評価
            specific_words = ['方法', '手順', '例', '事例', 'ツール', '技術', '戦略']
            has_specificity = any(word in meta_description for word in specific_words)
            if has_specificity:
                description_score += 0.1
        
        description_score = min(1.0, description_score)
        
        result.add_score('description_quality', description_score, self.quality_weights['description_quality'])
        
        # メタ説明に関する提案
        if desc_length < self.seo_standards['description_min_length']:
            result.add_warning(f"メタ説明が短すぎます ({desc_length}文字 < {self.seo_standards['description_min_length']}文字)")
            result.add_suggestion("メタ説明をより詳細で魅力的にしてください")
        elif desc_length > self.seo_standards['description_max_length']:
            result.add_warning(f"メタ説明が長すぎます ({desc_length}文字 > {self.seo_standards['description_max_length']}文字)")
            result.add_suggestion("メタ説明を短縮してください")
        
        if not meta_description:
            result.add_error("メタ説明が設定されていません")
        
        result.quality_indicators.update({
            'description_length': desc_length,
            'description_length_optimal': self.seo_standards['description_min_length'] <= desc_length <= self.seo_standards['description_max_length'],
            'description_has_keywords': any(keyword.lower() in meta_description.lower() for keyword in (content.keywords or [])),
            'description_has_cta': any(word in meta_description for word in ['詳しく', '解説', '紹介'])
        })
    
    async def _evaluate_keyword_relevance(self, 
                                        content: MetadataGenerationResult, 
                                        original_content: Optional[str], 
                                        result: QualityValidationResult):
        """キーワード関連性の評価"""
        keywords = content.keywords or []
        keyword_score = 0.0
        
        # キーワード数の評価
        keyword_count = len(keywords)
        if self.seo_standards['min_keywords'] <= keyword_count <= self.seo_standards['max_keywords']:
            keyword_score += 0.3
        elif keyword_count > 0:
            if keyword_count < self.seo_standards['min_keywords']:
                keyword_score += 0.15 * (keyword_count / self.seo_standards['min_keywords'])
            else:
                keyword_score += 0.15
        
        # キーワードの関連性評価
        if keywords and original_content:
            content_lower = original_content.lower()
            relevant_keywords = sum(1 for keyword in keywords if keyword.lower() in content_lower)
            relevance_ratio = relevant_keywords / len(keywords)
            keyword_score += relevance_ratio * 0.4
        
        # キーワードの多様性評価
        if keywords:
            # 重複チェック
            unique_keywords = set(keyword.lower() for keyword in keywords)
            uniqueness_ratio = len(unique_keywords) / len(keywords)
            keyword_score += uniqueness_ratio * 0.2
            
            # 長さの多様性
            keyword_lengths = [len(keyword) for keyword in keywords]
            if keyword_lengths:
                length_variety = len(set(keyword_lengths)) / len(keyword_lengths)
                keyword_score += length_variety * 0.1
        
        keyword_score = min(1.0, keyword_score)
        
        result.add_score('keyword_relevance', keyword_score, self.quality_weights['keyword_relevance'])
        
        # キーワードに関する提案
        if keyword_count < self.seo_standards['min_keywords']:
            result.add_warning(f"キーワードが少なすぎます ({keyword_count}個 < {self.seo_standards['min_keywords']}個)")
            result.add_suggestion("関連するキーワードを追加してください")
        elif keyword_count > self.seo_standards['max_keywords']:
            result.add_warning(f"キーワードが多すぎます ({keyword_count}個 > {self.seo_standards['max_keywords']}個)")
            result.add_suggestion("最も重要なキーワードに絞り込んでください")
        
        if not keywords:
            result.add_error("キーワードが設定されていません")
        
        # 重複キーワードのチェック
        if keywords:
            duplicates = []
            seen = set()
            for keyword in keywords:
                if keyword.lower() in seen:
                    duplicates.append(keyword)
                seen.add(keyword.lower())
            
            if duplicates:
                result.add_warning(f"重複するキーワードがあります: {', '.join(duplicates)}")
        
        result.quality_indicators.update({
            'keyword_count': keyword_count,
            'keyword_count_optimal': self.seo_standards['min_keywords'] <= keyword_count <= self.seo_standards['max_keywords'],
            'keyword_relevance_ratio': relevant_keywords / len(keywords) if keywords and original_content else 0,
            'keyword_uniqueness': len(set(keyword.lower() for keyword in keywords)) / len(keywords) if keywords else 0
        })
    
    async def _evaluate_category_accuracy(self, 
                                        content: MetadataGenerationResult, 
                                        original_content: Optional[str], 
                                        result: QualityValidationResult):
        """カテゴリ正確性の評価"""
        categories = content.categories or []
        category_score = 0.0
        
        # カテゴリ数の評価
        category_count = len(categories)
        if self.seo_standards['min_categories'] <= category_count <= self.seo_standards['max_categories']:
            category_score += 0.4
        elif category_count > 0:
            if category_count < self.seo_standards['min_categories']:
                category_score += 0.2 * (category_count / self.seo_standards['min_categories'])
            else:
                category_score += 0.2
        
        # カテゴリの適切性評価
        if categories:
            # 技術関連カテゴリの検出
            tech_categories = ['AI', '技術', 'プログラミング', 'データサイエンス', 'クラウド', 'セキュリティ']
            has_tech_category = any(cat in tech_categories for cat in categories)
            
            if original_content and has_tech_category:
                # 技術的内容との一致性
                tech_terms = ['AI', '機械学習', 'プログラミング', 'データ', 'システム', 'API']
                has_tech_content = any(term in original_content for term in tech_terms)
                if has_tech_content:
                    category_score += 0.3
            
            # カテゴリの具体性
            generic_categories = ['その他', '一般', '情報', 'ニュース']
            specific_categories = [cat for cat in categories if cat not in generic_categories]
            specificity_ratio = len(specific_categories) / len(categories)
            category_score += specificity_ratio * 0.3
        
        category_score = min(1.0, category_score)
        
        result.add_score('category_accuracy', category_score, self.quality_weights['category_accuracy'])
        
        # カテゴリに関する提案
        if category_count < self.seo_standards['min_categories']:
            result.add_warning(f"カテゴリが少なすぎます ({category_count}個)")
            result.add_suggestion("適切なカテゴリを追加してください")
        elif category_count > self.seo_standards['max_categories']:
            result.add_warning(f"カテゴリが多すぎます ({category_count}個)")
            result.add_suggestion("最も関連性の高いカテゴリに絞り込んでください")
        
        if not categories:
            result.add_error("カテゴリが設定されていません")
        
        result.quality_indicators.update({
            'category_count': category_count,
            'category_count_optimal': self.seo_standards['min_categories'] <= category_count <= self.seo_standards['max_categories'],
            'has_tech_category': any(cat in ['AI', '技術', 'プログラミング'] for cat in categories),
            'category_specificity': len([cat for cat in categories if cat not in ['その他', '一般']]) / len(categories) if categories else 0
        })
    
    async def _evaluate_tag_effectiveness(self, 
                                        content: MetadataGenerationResult, 
                                        original_content: Optional[str], 
                                        result: QualityValidationResult):
        """タグ効果性の評価"""
        tags = content.tags or []
        tag_score = 0.0
        
        # タグ数の評価
        tag_count = len(tags)
        if self.seo_standards['min_tags'] <= tag_count <= self.seo_standards['max_tags']:
            tag_score += 0.3
        elif tag_count > 0:
            if tag_count < self.seo_standards['min_tags']:
                tag_score += 0.15 * (tag_count / self.seo_standards['min_tags'])
            else:
                tag_score += 0.15
        
        # タグの多様性評価
        if tags:
            # 長さの多様性
            tag_lengths = [len(tag) for tag in tags]
            length_variety = len(set(tag_lengths)) / len(tag_lengths) if tag_lengths else 0
            tag_score += length_variety * 0.2
            
            # カテゴリとの重複チェック
            categories = content.categories or []
            non_duplicate_tags = [tag for tag in tags if tag not in categories]
            uniqueness_ratio = len(non_duplicate_tags) / len(tags)
            tag_score += uniqueness_ratio * 0.3
            
            # 具体性の評価
            specific_tags = [tag for tag in tags if len(tag) > 2 and not tag in ['AI', 'IT']]
            specificity_ratio = len(specific_tags) / len(tags)
            tag_score += specificity_ratio * 0.2
        
        tag_score = min(1.0, tag_score)
        
        result.add_score('tag_effectiveness', tag_score, self.quality_weights['tag_effectiveness'])
        
        # タグに関する提案
        if tag_count < self.seo_standards['min_tags']:
            result.add_warning(f"タグが少なすぎます ({tag_count}個)")
            result.add_suggestion("関連するタグを追加してください")
        elif tag_count > self.seo_standards['max_tags']:
            result.add_warning(f"タグが多すぎます ({tag_count}個)")
            result.add_suggestion("最も効果的なタグに絞り込んでください")
        
        if not tags:
            result.add_error("タグが設定されていません")
        
        # カテゴリとの重複チェック
        if tags and content.categories:
            duplicates = [tag for tag in tags if tag in content.categories]
            if duplicates:
                result.add_warning(f"カテゴリと重複するタグがあります: {', '.join(duplicates)}")
        
        result.quality_indicators.update({
            'tag_count': tag_count,
            'tag_count_optimal': self.seo_standards['min_tags'] <= tag_count <= self.seo_standards['max_tags'],
            'tag_category_overlap': len([tag for tag in tags if tag in (content.categories or [])]),
            'tag_specificity': len([tag for tag in tags if len(tag) > 2]) / len(tags) if tags else 0
        })
    
    async def _evaluate_seo_compliance(self, 
                                     content: MetadataGenerationResult, 
                                     result: QualityValidationResult):
        """SEO準拠性の評価"""
        seo_score = 0.0
        
        # 必須要素の存在確認
        has_title = bool(content.seo_title and content.seo_title.strip())
        has_description = bool(content.meta_description and content.meta_description.strip())
        has_keywords = bool(content.keywords and len(content.keywords) > 0)
        
        if has_title:
            seo_score += 0.4
        if has_description:
            seo_score += 0.4
        if has_keywords:
            seo_score += 0.2
        
        result.add_score('seo_compliance', seo_score, self.quality_weights['seo_compliance'])
        
        # SEO準拠に関する提案
        if not has_title:
            result.add_error("SEOタイトルが必要です")
        if not has_description:
            result.add_error("メタ説明が必要です")
        if not has_keywords:
            result.add_error("キーワードが必要です")
        
        result.quality_indicators.update({
            'seo_title_present': has_title,
            'meta_description_present': has_description,
            'keywords_present': has_keywords,
            'seo_completeness': sum([has_title, has_description, has_keywords]) / 3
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
    
    def _generate_improvement_suggestions(self, 
                                        content: MetadataGenerationResult, 
                                        result: QualityValidationResult):
        """改善提案の生成"""
        # 具体的な改善提案
        if result.scores.get('title_optimization', 0) < 0.7:
            result.add_suggestion("SEOタイトルにキーワードを含め、20-60文字の範囲で最適化してください")
        
        if result.scores.get('description_quality', 0) < 0.7:
            result.add_suggestion("メタ説明を120-160文字で、行動を促す表現を含めて作成してください")
        
        if result.scores.get('keyword_relevance', 0) < 0.7:
            result.add_suggestion("記事内容に関連する3-10個のキーワードを選定してください")
        
        if result.scores.get('category_accuracy', 0) < 0.7:
            result.add_suggestion("記事内容に適した具体的なカテゴリを1-5個選択してください")
        
        if result.scores.get('tag_effectiveness', 0) < 0.7:
            result.add_suggestion("カテゴリと重複しない効果的なタグを3-10個設定してください")
    
    async def _perform_detailed_analysis(self, 
                                       content: MetadataGenerationResult, 
                                       original_content: Optional[str], 
                                       result: QualityValidationResult):
        """詳細分析の実行"""
        detailed_analysis = {
            'keyword_analysis': self._analyze_keywords_deeply(content.keywords or [], original_content),
            'semantic_analysis': self._analyze_semantic_relevance(content, original_content),
            'competitive_analysis': self._analyze_competitive_potential(content),
            'localization_analysis': self._analyze_localization_quality(content)
        }
        
        result.validation_details['detailed_analysis'] = detailed_analysis
    
    def _analyze_keywords_deeply(self, keywords: List[str], original_content: Optional[str]) -> Dict[str, Any]:
        """キーワードの深い分析"""
        if not keywords:
            return {}
        
        analysis = {
            'keyword_types': {
                'short_tail': len([k for k in keywords if len(k.split()) <= 2]),
                'long_tail': len([k for k in keywords if len(k.split()) > 2])
            },
            'keyword_categories': {
                'technical': len([k for k in keywords if any(term in k.lower() for term in ['ai', 'api', 'システム', '技術'])]),
                'action': len([k for k in keywords if any(term in k.lower() for term in ['方法', '使い方', '活用', '実装'])]),
                'descriptive': len([k for k in keywords if any(term in k.lower() for term in ['最新', '効果的', '簡単', '詳細'])])
            }
        }
        
        if original_content:
            content_lower = original_content.lower()
            analysis['content_relevance'] = {
                'mentioned_keywords': [k for k in keywords if k.lower() in content_lower],
                'relevance_score': len([k for k in keywords if k.lower() in content_lower]) / len(keywords)
            }
        
        return analysis
    
    def _analyze_semantic_relevance(self, content: MetadataGenerationResult, original_content: Optional[str]) -> Dict[str, Any]:
        """意味的関連性の分析"""
        if not original_content:
            return {}
        
        # 簡易的な意味分析
        title_words = set((content.seo_title or '').lower().split())
        desc_words = set((content.meta_description or '').lower().split())
        keyword_words = set(' '.join(content.keywords or []).lower().split())
        content_words = set(original_content.lower().split())
        
        return {
            'title_content_overlap': len(title_words & content_words) / len(title_words) if title_words else 0,
            'description_content_overlap': len(desc_words & content_words) / len(desc_words) if desc_words else 0,
            'keyword_content_overlap': len(keyword_words & content_words) / len(keyword_words) if keyword_words else 0,
            'metadata_consistency': len(title_words & desc_words & keyword_words) / max(len(title_words | desc_words | keyword_words), 1)
        }
    
    def _analyze_competitive_potential(self, content: MetadataGenerationResult) -> Dict[str, Any]:
        """競合性ポテンシャルの分析"""
        # 簡易的な競合分析
        keywords = content.keywords or []
        
        # 競合度の推定（キーワードの一般性に基づく）
        generic_keywords = ['AI', '技術', '方法', '使い方', '最新']
        specific_keywords = [k for k in keywords if k not in generic_keywords and len(k) > 3]
        
        return {
            'generic_keyword_ratio': len([k for k in keywords if k in generic_keywords]) / len(keywords) if keywords else 0,
            'specific_keyword_ratio': len(specific_keywords) / len(keywords) if keywords else 0,
            'estimated_competition': 'high' if len(generic_keywords) > len(specific_keywords) else 'medium',
            'niche_potential': len(specific_keywords) / max(len(keywords), 1)
        }
    
    def _analyze_localization_quality(self, content: MetadataGenerationResult) -> Dict[str, Any]:
        """ローカライゼーション品質の分析"""
        # 日本語特有の分析
        title = content.seo_title or ''
        description = content.meta_description or ''
        
        # ひらがな・カタカナ・漢字の分布
        def analyze_japanese_chars(text):
            if not text:
                return {'hiragana': 0, 'katakana': 0, 'kanji': 0, 'other': 0}
            
            hiragana = len(re.findall(r'[ひらがな]', text))
            katakana = len(re.findall(r'[カタカナ]', text))
            kanji = len(re.findall(r'[一-龯]', text))
            other = len(text) - hiragana - katakana - kanji
            
            return {
                'hiragana': hiragana / len(text),
                'katakana': katakana / len(text),
                'kanji': kanji / len(text),
                'other': other / len(text)
            }
        
        return {
            'title_japanese_distribution': analyze_japanese_chars(title),
            'description_japanese_distribution': analyze_japanese_chars(description),
            'uses_japanese_punctuation': '。' in description or '、' in description,
            'natural_japanese_flow': not bool(re.search(r'[a-zA-Z]{10,}', title + description))
        }