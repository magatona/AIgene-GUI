#!/usr/bin/env python3
"""
独自性・オリジナリティ強化システム

競合コンテンツとの類似性チェック、独自の視点生成、
オリジナリティスコア算出、差別化要素の自動追加を行う。
"""

import os
import logging
import re
import json
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime
from collections import Counter
import hashlib

logger = logging.getLogger(__name__)

@dataclass
class SimilarityResult:
    """類似性チェック結果"""
    competitor_title: str
    competitor_url: str
    similarity_score: float  # 0.0-1.0
    similar_sections: List[str]
    overlap_percentage: float
    
@dataclass
class UniqueAngle:
    """独自の視点・切り口"""
    angle_type: str  # "perspective", "approach", "focus", "audience"
    title: str
    description: str
    implementation_suggestion: str
    value_proposition: str
    
@dataclass
class OriginalityScore:
    """オリジナリティスコア"""
    total_score: float  # 0.0-100.0
    content_uniqueness: float  # 0.0-100.0
    approach_originality: float  # 0.0-100.0
    perspective_novelty: float  # 0.0-100.0
    value_differentiation: float  # 0.0-100.0
    grade: str  # S, A, B, C, D
    
@dataclass
class DifferentiationElement:
    """差別化要素"""
    element_type: str  # "unique_data", "personal_experience", "exclusive_method", "insider_tip"
    title: str
    content: str
    integration_point: str  # どこに統合するか
    value_add: str  # 追加価値の説明


class OriginalityEnhancer:
    """独自性・オリジナリティ強化システム"""
    
    def __init__(self, provider: str = "gemini"):
        """初期化
        
        Args:
            provider: AI プロバイダー ("gemini" または "claude")
        """
        self.provider = provider
        self.api_key = self._get_api_key()
        
        # 類似性判定の閾値
        self.similarity_threshold = 0.7  # 70%以上で類似と判定
        self.high_similarity_threshold = 0.85  # 85%以上で高類似と判定
        
        # 独自性評価の重み
        self.originality_weights = {
            "content_uniqueness": 0.3,
            "approach_originality": 0.25,
            "perspective_novelty": 0.25,
            "value_differentiation": 0.2
        }
        
        logger.info(f"独自性強化システムを初期化しました (プロバイダー: {provider})")
    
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
    
    def check_content_similarity(self, content: str, competitors: List[Dict[str, Any]]) -> List[SimilarityResult]:
        """競合コンテンツとの類似性チェック
        
        Args:
            content: チェック対象のコンテンツ
            competitors: 競合コンテンツのリスト
            
        Returns:
            類似性チェック結果のリスト
        """
        logger.info("🔍 競合コンテンツとの類似性チェック開始")
        
        similarity_results = []
        
        # コンテンツを正規化
        normalized_content = self._normalize_content(content)
        content_sentences = self._extract_sentences(normalized_content)
        content_keywords = self._extract_keywords(normalized_content)
        
        for competitor in competitors:
            try:
                comp_title = competitor.get('title', '')
                comp_url = competitor.get('url', '')
                comp_snippet = competitor.get('snippet', '')
                
                # 競合コンテンツを正規化
                normalized_comp = self._normalize_content(f"{comp_title} {comp_snippet}")
                comp_sentences = self._extract_sentences(normalized_comp)
                comp_keywords = self._extract_keywords(normalized_comp)
                
                # 類似度計算
                similarity_score = self._calculate_similarity(
                    content_sentences, comp_sentences,
                    content_keywords, comp_keywords
                )
                
                # 類似セクションの特定
                similar_sections = self._find_similar_sections(
                    content_sentences, comp_sentences
                )
                
                # 重複率計算
                overlap_percentage = self._calculate_overlap_percentage(
                    content_keywords, comp_keywords
                )
                
                result = SimilarityResult(
                    competitor_title=comp_title,
                    competitor_url=comp_url,
                    similarity_score=similarity_score,
                    similar_sections=similar_sections,
                    overlap_percentage=overlap_percentage
                )
                
                similarity_results.append(result)
                
            except Exception as e:
                logger.warning(f"競合分析エラー ({comp_title}): {e}")
                continue
        
        # 類似度でソート
        similarity_results.sort(key=lambda x: x.similarity_score, reverse=True)
        
        logger.info(f"✅ 類似性チェック完了: {len(similarity_results)}件の競合を分析")
        return similarity_results
    
    def generate_unique_angles(self, topic: str, competitors: List[Dict[str, Any]], 
                             content_gaps: List[Dict[str, Any]] = None) -> List[UniqueAngle]:
        """独自の視点・切り口を自動生成
        
        Args:
            topic: トピック
            competitors: 競合コンテンツ
            content_gaps: コンテンツギャップ（オプション）
            
        Returns:
            独自の視点・切り口のリスト
        """
        logger.info("💡 独自の視点・切り口を生成中")
        
        try:
            # 競合分析から不足している視点を特定
            competitor_angles = self._analyze_competitor_angles(competitors)
            
            # コンテンツギャップから機会を特定
            gap_opportunities = []
            if content_gaps:
                gap_opportunities = self._extract_gap_opportunities(content_gaps)
            
            # AI を使用して独自の視点を生成
            unique_angles = self._generate_angles_with_ai(topic, competitor_angles, gap_opportunities)
            
            logger.info(f"✅ 独自の視点生成完了: {len(unique_angles)}個の視点を生成")
            return unique_angles
            
        except Exception as e:
            logger.error(f"独自視点生成エラー: {e}")
            return self._generate_fallback_angles(topic)
    
    def calculate_originality_score(self, content: str, similarity_results: List[SimilarityResult],
                                  unique_angles: List[UniqueAngle]) -> OriginalityScore:
        """オリジナリティスコア算出
        
        Args:
            content: 評価対象のコンテンツ
            similarity_results: 類似性チェック結果
            unique_angles: 独自の視点
            
        Returns:
            オリジナリティスコア
        """
        logger.info("📊 オリジナリティスコア算出中")
        
        # 1. コンテンツ独自性スコア (類似性の逆)
        content_uniqueness = self._calculate_content_uniqueness(similarity_results)
        
        # 2. アプローチ独自性スコア
        approach_originality = self._calculate_approach_originality(content, unique_angles)
        
        # 3. 視点新規性スコア
        perspective_novelty = self._calculate_perspective_novelty(content, unique_angles)
        
        # 4. 価値差別化スコア
        value_differentiation = self._calculate_value_differentiation(content)
        
        # 総合スコア計算
        total_score = (
            content_uniqueness * self.originality_weights["content_uniqueness"] +
            approach_originality * self.originality_weights["approach_originality"] +
            perspective_novelty * self.originality_weights["perspective_novelty"] +
            value_differentiation * self.originality_weights["value_differentiation"]
        )
        
        # グレード算出
        grade = self._calculate_grade(total_score)
        
        score = OriginalityScore(
            total_score=total_score,
            content_uniqueness=content_uniqueness,
            approach_originality=approach_originality,
            perspective_novelty=perspective_novelty,
            value_differentiation=value_differentiation,
            grade=grade
        )
        
        logger.info(f"✅ オリジナリティスコア: {total_score:.1f}点 (グレード: {grade})")
        return score
    
    def add_differentiation_elements(self, content: str, topic: str, 
                                   originality_score: OriginalityScore,
                                   unique_angles: List[UniqueAngle]) -> Tuple[str, List[DifferentiationElement]]:
        """差別化要素の自動追加
        
        Args:
            content: 元のコンテンツ
            topic: トピック
            originality_score: オリジナリティスコア
            unique_angles: 独自の視点
            
        Returns:
            (強化されたコンテンツ, 追加された差別化要素のリスト)
        """
        logger.info("🚀 差別化要素の自動追加中")
        
        try:
            # 必要な差別化要素を特定
            needed_elements = self._identify_needed_elements(originality_score)
            
            # 差別化要素を生成
            differentiation_elements = self._generate_differentiation_elements(
                topic, content, needed_elements, unique_angles
            )
            
            # コンテンツに統合
            enhanced_content = self._integrate_elements_into_content(
                content, differentiation_elements
            )
            
            logger.info(f"✅ 差別化要素追加完了: {len(differentiation_elements)}個の要素を追加")
            return enhanced_content, differentiation_elements
            
        except Exception as e:
            logger.error(f"差別化要素追加エラー: {e}")
            return content, []
    
    # プライベートメソッド
    
    def _normalize_content(self, content: str) -> str:
        """コンテンツの正規化"""
        # HTMLタグ除去
        content = re.sub(r'<[^>]+>', '', content)
        
        # Markdownマーカー除去
        content = re.sub(r'[#*`\[\]()]', '', content)
        
        # 余分な空白除去
        content = re.sub(r'\s+', ' ', content)
        
        # 小文字化
        content = content.lower().strip()
        
        return content
    
    def _extract_sentences(self, content: str) -> List[str]:
        """文章を抽出"""
        # 句読点で分割
        sentences = re.split(r'[。！？\.\!\?]', content)
        
        # 空文字と短すぎる文を除去
        sentences = [s.strip() for s in sentences if len(s.strip()) > 10]
        
        return sentences
    
    def _extract_keywords(self, content: str) -> List[str]:
        """キーワードを抽出"""
        # 単語に分割
        words = re.findall(r'\b\w+\b', content)
        
        # ストップワード除去
        stop_words = {
            'の', 'に', 'は', 'を', 'が', 'で', 'と', 'から', 'まで', 'について',
            'する', 'した', 'される', 'できる', 'ある', 'いる', 'なる', 'れる',
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had'
        }
        
        # フィルタリング
        keywords = [word for word in words if len(word) > 2 and word not in stop_words]
        
        # 頻度でソート
        word_counts = Counter(keywords)
        return [word for word, count in word_counts.most_common(50)]
    
    def _calculate_similarity(self, sentences1: List[str], sentences2: List[str],
                            keywords1: List[str], keywords2: List[str]) -> float:
        """類似度計算"""
        # 文章レベルの類似度
        sentence_similarity = self._jaccard_similarity(
            set(sentences1), set(sentences2)
        )
        
        # キーワードレベルの類似度
        keyword_similarity = self._jaccard_similarity(
            set(keywords1[:20]), set(keywords2[:20])
        )
        
        # 重み付き平均
        similarity = (sentence_similarity * 0.6 + keyword_similarity * 0.4)
        
        return similarity
    
    def _jaccard_similarity(self, set1: set, set2: set) -> float:
        """Jaccard類似度計算"""
        if not set1 and not set2:
            return 1.0
        
        intersection = len(set1.intersection(set2))
        union = len(set1.union(set2))
        
        return intersection / union if union > 0 else 0.0
    
    def _find_similar_sections(self, sentences1: List[str], sentences2: List[str]) -> List[str]:
        """類似セクションを特定"""
        similar_sections = []
        
        for sentence1 in sentences1:
            for sentence2 in sentences2:
                # 単語レベルでの類似度チェック
                words1 = set(sentence1.split())
                words2 = set(sentence2.split())
                
                similarity = self._jaccard_similarity(words1, words2)
                
                if similarity > 0.5:  # 50%以上類似
                    similar_sections.append(sentence1[:100] + "...")
                    break
        
        return similar_sections[:5]  # 上位5件
    
    def _calculate_overlap_percentage(self, keywords1: List[str], keywords2: List[str]) -> float:
        """重複率計算"""
        set1 = set(keywords1[:20])
        set2 = set(keywords2[:20])
        
        if not set1:
            return 0.0
        
        overlap = len(set1.intersection(set2))
        return (overlap / len(set1)) * 100
    
    def _analyze_competitor_angles(self, competitors: List[Dict[str, Any]]) -> List[str]:
        """競合の視点を分析"""
        angles = []
        
        for competitor in competitors:
            title = competitor.get('title', '').lower()
            snippet = competitor.get('snippet', '').lower()
            
            # 一般的な視点パターンを特定
            if 'how to' in title or 'やり方' in title:
                angles.append('tutorial')
            elif 'guide' in title or 'ガイド' in title:
                angles.append('guide')
            elif '比較' in title or 'comparison' in title:
                angles.append('comparison')
            elif 'tips' in title or 'コツ' in title:
                angles.append('tips')
            elif '事例' in title or 'case' in title:
                angles.append('case_study')
        
        return list(set(angles))  # 重複除去
    
    def _extract_gap_opportunities(self, content_gaps: List[Dict[str, Any]]) -> List[str]:
        """ギャップから機会を抽出"""
        opportunities = []
        
        for gap in content_gaps:
            gap_type = gap.get('gap_type', '')
            suggested_approach = gap.get('suggested_approach', '')
            
            if gap_type == 'missing_angle':
                opportunities.append(f"missing_{suggested_approach}")
            elif gap_type == 'shallow_coverage':
                opportunities.append('deep_dive')
            elif gap_type == 'outdated_info':
                opportunities.append('current_update')
        
        return opportunities
    
    def _generate_angles_with_ai(self, topic: str, competitor_angles: List[str], 
                               gap_opportunities: List[str]) -> List[UniqueAngle]:
        """AI を使用して独自の視点を生成"""
        try:
            prompt = f"""
以下のトピックについて、競合にない独自の視点・切り口を5つ生成してください。

【トピック】
{topic}

【競合が使用している視点】
{', '.join(competitor_angles) if competitor_angles else 'なし'}

【特定されたギャップ機会】
{', '.join(gap_opportunities) if gap_opportunities else 'なし'}

【要求する独自視点の種類】
1. 異なる対象読者層からのアプローチ
2. 新しい問題解決の切り口
3. 独自の専門知識・経験の活用
4. 実践的な応用例の提示
5. 業界の裏側・インサイダー情報

各視点について以下の情報を含むJSONで出力してください：

{{
  "unique_angles": [
    {{
      "angle_type": "perspective|approach|focus|audience",
      "title": "視点のタイトル",
      "description": "視点の詳細説明",
      "implementation_suggestion": "実装方法の提案",
      "value_proposition": "読者への価値提案"
    }}
  ]
}}
"""
            
            if self.provider == "gemini":
                result = self._generate_with_gemini(prompt)
            else:
                result = self._generate_with_claude(prompt)
            
            if result.get('success'):
                data = result.get('data', {})
                angles_data = data.get('unique_angles', [])
                
                angles = []
                for angle_data in angles_data:
                    angle = UniqueAngle(
                        angle_type=angle_data.get('angle_type', 'perspective'),
                        title=angle_data.get('title', ''),
                        description=angle_data.get('description', ''),
                        implementation_suggestion=angle_data.get('implementation_suggestion', ''),
                        value_proposition=angle_data.get('value_proposition', '')
                    )
                    angles.append(angle)
                
                return angles
            
        except Exception as e:
            logger.warning(f"AI視点生成エラー: {e}")
        
        return self._generate_fallback_angles(topic)
    
    def _generate_fallback_angles(self, topic: str) -> List[UniqueAngle]:
        """フォールバック: 基本的な独自視点を生成"""
        fallback_angles = [
            UniqueAngle(
                angle_type="audience",
                title="初心者向けの実践的アプローチ",
                description="専門知識がない人でも理解できる段階的な説明",
                implementation_suggestion="基礎から応用まで段階的に解説",
                value_proposition="誰でも実践できる具体的な手順"
            ),
            UniqueAngle(
                angle_type="approach",
                title="実際の失敗例から学ぶ方法",
                description="よくある失敗とその対処法に焦点を当てる",
                implementation_suggestion="失敗事例と解決策をセットで紹介",
                value_proposition="失敗を避けて効率的に成果を得る"
            ),
            UniqueAngle(
                angle_type="perspective",
                title="コスト効率を重視した実装",
                description="予算を抑えながら最大の効果を得る方法",
                implementation_suggestion="低コスト・高効果の手法を中心に解説",
                value_proposition="少ない投資で大きな成果を実現"
            )
        ]
        
        return fallback_angles
    
    def _calculate_content_uniqueness(self, similarity_results: List[SimilarityResult]) -> float:
        """コンテンツ独自性スコア計算"""
        if not similarity_results:
            return 90.0  # 競合がない場合は高スコア
        
        # 最高類似度を取得
        max_similarity = max(result.similarity_score for result in similarity_results)
        
        # 類似度の逆数をスコアとする
        uniqueness_score = (1.0 - max_similarity) * 100
        
        # 高類似度の競合が多い場合はペナルティ
        high_similarity_count = sum(1 for result in similarity_results 
                                  if result.similarity_score > self.similarity_threshold)
        
        if high_similarity_count > 3:
            uniqueness_score *= 0.8
        
        return max(0.0, min(100.0, uniqueness_score))
    
    def _calculate_approach_originality(self, content: str, unique_angles: List[UniqueAngle]) -> float:
        """アプローチ独自性スコア計算"""
        base_score = 60.0
        
        # 独自視点の数によるボーナス
        angle_bonus = min(30.0, len(unique_angles) * 6)
        
        # コンテンツ内の独自要素チェック
        originality_indicators = [
            '独自', 'オリジナル', '新しい', '革新', '画期的',
            '秘密', 'コツ', 'ポイント', 'テクニック', '裏技',
            '実際に', '経験', '事例', 'ケース', '具体的'
        ]
        
        indicator_count = sum(1 for indicator in originality_indicators 
                            if indicator in content)
        
        indicator_bonus = min(10.0, indicator_count * 2)
        
        return min(100.0, base_score + angle_bonus + indicator_bonus)
    
    def _calculate_perspective_novelty(self, content: str, unique_angles: List[UniqueAngle]) -> float:
        """視点新規性スコア計算"""
        base_score = 50.0
        
        # 視点の多様性チェック
        angle_types = set(angle.angle_type for angle in unique_angles)
        diversity_bonus = len(angle_types) * 10
        
        # 新規性を示すキーワード
        novelty_keywords = [
            '新しい視点', '異なる角度', '別のアプローチ', '独特な',
            '従来とは違う', '革新的な', '画期的な', '斬新な'
        ]
        
        novelty_count = sum(1 for keyword in novelty_keywords 
                          if keyword in content)
        
        novelty_bonus = novelty_count * 5
        
        return min(100.0, base_score + diversity_bonus + novelty_bonus)
    
    def _calculate_value_differentiation(self, content: str) -> float:
        """価値差別化スコア計算"""
        base_score = 55.0
        
        # 価値提案キーワード
        value_keywords = [
            '効果', '結果', '成果', 'メリット', '利益',
            '改善', '向上', '最適化', '効率', '節約',
            '短縮', '削減', '簡単', '便利', '実用的'
        ]
        
        value_count = sum(1 for keyword in value_keywords 
                        if keyword in content)
        
        value_bonus = min(30.0, value_count * 3)
        
        # 具体的な数値・データの存在
        numeric_patterns = re.findall(r'\d+%|\d+円|\d+時間|\d+分|\d+倍', content)
        numeric_bonus = min(15.0, len(numeric_patterns) * 3)
        
        return min(100.0, base_score + value_bonus + numeric_bonus)
    
    def _calculate_grade(self, score: float) -> str:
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
    
    def _identify_needed_elements(self, originality_score: OriginalityScore) -> List[str]:
        """必要な差別化要素を特定"""
        needed_elements = []
        
        if originality_score.content_uniqueness < 70:
            needed_elements.append('unique_data')
        
        if originality_score.approach_originality < 70:
            needed_elements.append('exclusive_method')
        
        if originality_score.perspective_novelty < 70:
            needed_elements.append('personal_experience')
        
        if originality_score.value_differentiation < 70:
            needed_elements.append('insider_tip')
        
        # 最低限の要素を保証
        if not needed_elements:
            needed_elements = ['unique_data', 'personal_experience']
        
        return needed_elements
    
    def _generate_differentiation_elements(self, topic: str, content: str, 
                                         needed_elements: List[str],
                                         unique_angles: List[UniqueAngle]) -> List[DifferentiationElement]:
        """差別化要素を生成"""
        elements = []
        
        for element_type in needed_elements:
            try:
                element = self._generate_single_element(topic, content, element_type, unique_angles)
                if element:
                    elements.append(element)
            except Exception as e:
                logger.warning(f"差別化要素生成エラー ({element_type}): {e}")
                continue
        
        return elements
    
    def _generate_single_element(self, topic: str, content: str, element_type: str,
                               unique_angles: List[UniqueAngle]) -> Optional[DifferentiationElement]:
        """単一の差別化要素を生成"""
        element_templates = {
            'unique_data': {
                'title': f'{topic}に関する独自データ・統計',
                'content': f'{topic}の最新データと分析結果を独自の視点で解説',
                'integration_point': '導入部または根拠説明部分',
                'value_add': '他では得られない最新の実データを提供'
            },
            'personal_experience': {
                'title': f'{topic}での実体験・失敗談',
                'content': f'{topic}に関する実際の経験と学んだ教訓',
                'integration_point': '事例紹介部分',
                'value_add': 'リアルな体験に基づく実践的なアドバイス'
            },
            'exclusive_method': {
                'title': f'{topic}の独自手法・テクニック',
                'content': f'{topic}に対する独自のアプローチ方法',
                'integration_point': '解決策・手順説明部分',
                'value_add': '他にはない効果的な実践方法'
            },
            'insider_tip': {
                'title': f'{topic}の業界インサイダー情報',
                'content': f'{topic}に関する業界の裏側情報・専門家のコツ',
                'integration_point': 'ポイント・コツ説明部分',
                'value_add': '一般には知られていない専門的な知識'
            }
        }
        
        template = element_templates.get(element_type)
        if not template:
            return None
        
        return DifferentiationElement(
            element_type=element_type,
            title=template['title'],
            content=template['content'],
            integration_point=template['integration_point'],
            value_add=template['value_add']
        )
    
    def _integrate_elements_into_content(self, content: str, 
                                       elements: List[DifferentiationElement]) -> str:
        """差別化要素をコンテンツに統合"""
        enhanced_content = content
        
        for element in elements:
            # 統合ポイントを特定
            integration_section = self._find_integration_point(enhanced_content, element.integration_point)
            
            if integration_section:
                # 要素を統合
                element_text = f"\n\n### 💡 {element.title}\n\n{element.content}\n\n"
                enhanced_content = enhanced_content.replace(
                    integration_section, 
                    integration_section + element_text
                )
        
        return enhanced_content
    
    def _find_integration_point(self, content: str, integration_hint: str) -> Optional[str]:
        """統合ポイントを特定"""
        lines = content.split('\n')
        
        # セクション見出しを探す
        for i, line in enumerate(lines):
            if line.startswith('##'):
                # 次のセクションまでの内容を返す
                section_lines = [line]
                for j in range(i + 1, len(lines)):
                    if lines[j].startswith('##'):
                        break
                    section_lines.append(lines[j])
                
                section_content = '\n'.join(section_lines)
                
                # 統合ヒントに基づいて適切なセクションを選択
                if ('導入' in integration_hint and ('はじめに' in line or '概要' in line)) or \
                   ('事例' in integration_hint and ('事例' in line or 'ケース' in line)) or \
                   ('解決策' in integration_hint and ('方法' in line or '手順' in line)) or \
                   ('ポイント' in integration_hint and ('ポイント' in line or 'コツ' in line)):
                    return section_content
        
        # デフォルト: 最初のセクションの後
        first_section_end = content.find('\n##', content.find('##') + 1)
        if first_section_end > 0:
            return content[:first_section_end]
        
        return None
    
    def _generate_with_gemini(self, prompt: str) -> Dict[str, Any]:
        """Gemini でコンテンツ生成"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            
            model = genai.GenerativeModel("gemini-1.5-pro-latest")
            response = model.generate_content(prompt)
            
            if response and hasattr(response, 'text') and response.text:
                # JSON解析を試行
                content_data = self._parse_json_response(response.text)
                
                if content_data:
                    return {
                        "success": True,
                        "data": content_data
                    }
            
            return {
                "success": False,
                "error": "Geminiからの応答が空でした"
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
                max_tokens=4000,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            
            if response and response.content:
                content_text = response.content[0].text
                content_data = self._parse_json_response(content_text)
                
                if content_data:
                    return {
                        "success": True,
                        "data": content_data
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
            # JSONブロックを探す
            json_match = re.search(r'```json\s*\n(.*?)\n```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
                return json.loads(json_str)
            
            # 生のJSONオブジェクトを探す
            start_idx = response_text.find('{')
            end_idx = response_text.rfind('}')
            
            if start_idx != -1 and end_idx != -1 and end_idx > start_idx:
                json_str = response_text[start_idx:end_idx+1]
                return json.loads(json_str)
            
            return None
            
        except json.JSONDecodeError as e:
            logger.warning(f"JSON解析エラー: {e}")
            return None
        except Exception as e:
            logger.error(f"レスポンス解析エラー: {e}")
            return None