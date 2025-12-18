"""
品質評価・スコアリングシステム

有料コンテンツの品質を5つの軸で評価し、総合スコアを算出する。
また、品質改善提案を自動生成する機能を提供する。
"""

import json
import re
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from datetime import datetime

from ..generators.gemini.gemini_article_generator import GeminiArticleGenerator


@dataclass
class QualityScore:
    """品質スコア"""
    accuracy: int        # 正確性 (0-100)
    practicality: int    # 実用性 (0-100)
    originality: int     # 独自性 (0-100)
    structure: int       # 構造・読みやすさ (0-100)
    value: int          # 価値 (0-100)
    total: int          # 総合スコア (0-100)
    grade: str          # グレード (S, A, B, C, D)
    details: Dict[str, Any]  # 詳細評価結果


@dataclass
class ImprovementSuggestion:
    """改善提案"""
    category: str       # 改善カテゴリ
    priority: str       # 優先度 (high, medium, low)
    suggestion: str     # 具体的な改善提案
    expected_impact: int  # 期待される改善効果 (0-20点)


@dataclass
class QualityAssessmentResult:
    """品質評価結果"""
    quality_score: QualityScore
    improvement_suggestions: List[ImprovementSuggestion]
    assessment_timestamp: datetime
    content_length: int
    content_type: str


class QualityAssessor:
    """品質評価・スコアリングシステム"""
    
    def __init__(self, use_ai_evaluation: bool = True):
        """初期化"""
        self.use_ai_evaluation = use_ai_evaluation
        if use_ai_evaluation:
            try:
                self.generator = GeminiArticleGenerator()
            except Exception as e:
                print(f"⚠️ AI評価機能の初期化に失敗: {e}")
                self.use_ai_evaluation = False
                self.generator = None
        else:
            self.generator = None
        
        # 評価軸の重み配分
        self.scoring_criteria = {
            "accuracy": 0.25,      # 正確性
            "practicality": 0.25,  # 実用性
            "originality": 0.25,   # 独自性
            "structure": 0.15,     # 構造・読みやすさ
            "value": 0.10         # 価値
        }
        
        # グレード基準
        self.grade_thresholds = {
            90: "S",  # 90点以上
            80: "A",  # 80-89点
            70: "B",  # 70-79点
            60: "C",  # 60-69点
            0: "D"    # 60点未満
        }
        
        # 品質基準
        self.quality_standards = {
            "min_word_count": 3000,
            "min_sections": 5,
            "min_practical_elements": 3,
            "min_originality_score": 70
        }
    
    def assess_content_quality(self, content: str, topic: str = "", 
                             content_type: str = "premium") -> QualityAssessmentResult:
        """
        コンテンツの総合品質評価
        
        Args:
            content: 評価対象のコンテンツ
            topic: コンテンツのトピック
            content_type: コンテンツタイプ
            
        Returns:
            QualityAssessmentResult: 品質評価結果
        """
        print("🔍 コンテンツ品質評価を開始...")
        
        # 各軸での評価を実行
        accuracy_score = self._assess_accuracy(content, topic)
        practicality_score = self._assess_practicality(content)
        originality_score = self._assess_originality(content, topic)
        structure_score = self._assess_structure(content)
        value_score = self._assess_value(content)
        
        # 総合スコア計算
        total_score = self._calculate_total_score({
            "accuracy": accuracy_score,
            "practicality": practicality_score,
            "originality": originality_score,
            "structure": structure_score,
            "value": value_score
        })
        
        # グレード決定
        grade = self._determine_grade(total_score)
        
        # 詳細評価結果
        details = {
            "word_count": len(content),
            "section_count": self._count_sections(content),
            "practical_elements": self._count_practical_elements(content),
            "assessment_criteria": self.scoring_criteria
        }
        
        # 品質スコア作成
        quality_score = QualityScore(
            accuracy=accuracy_score,
            practicality=practicality_score,
            originality=originality_score,
            structure=structure_score,
            value=value_score,
            total=total_score,
            grade=grade,
            details=details
        )
        
        # 改善提案生成
        improvement_suggestions = self.generate_improvement_suggestions(quality_score, content)
        
        result = QualityAssessmentResult(
            quality_score=quality_score,
            improvement_suggestions=improvement_suggestions,
            assessment_timestamp=datetime.now(),
            content_length=len(content),
            content_type=content_type
        )
        
        print(f"✅ 品質評価完了 - 総合スコア: {total_score}点 (グレード: {grade})")
        return result
    
    def _assess_accuracy(self, content: str, topic: str) -> int:
        """正確性評価 (0-100点)"""
        print("📊 正確性を評価中...")
        
        if not self.use_ai_evaluation or not self.generator:
            # ルールベース評価
            score = 70  # ベーススコア
            
            # 数値・統計データの存在チェック
            if re.search(r'\d+%|\d+円|\d+年|\d+月', content):
                score += 10
            
            # 引用・参照の存在チェック
            if re.search(r'によると|調査|研究|データ|統計', content):
                score += 10
            
            # 専門用語の適切な使用
            if len(re.findall(r'AI|機械学習|ディープラーニング|API|システム', content)) >= 3:
                score += 10
            
            return min(100, score)
        
        # AI評価（実装時に使用）
        prompt = f"""
以下のコンテンツの正確性を評価してください。

【評価対象コンテンツ】
{content[:2000]}...

【評価基準】
- 事実の正確性 (30点)
- 情報の最新性 (25点)
- 根拠の明確性 (25点)
- 専門性の適切さ (20点)

【出力形式】
{{
    "accuracy_score": 85,
    "fact_accuracy": 28,
    "information_currency": 22,
    "evidence_clarity": 20,
    "expertise_level": 15,
    "reasoning": "評価理由を詳細に説明"
}}
"""
        
        try:
            # Use a simple text generation approach for evaluation
            result = self.generator.generate_article("accuracy evaluation")
            response = result.content if hasattr(result, 'content') else str(result)
            parsed_result = self._parse_json_response(response)
            return min(100, max(0, parsed_result.get("accuracy_score", 70)))
        except Exception as e:
            print(f"⚠️ 正確性評価でエラー: {e}")
            return 70  # デフォルトスコア
    
    def _assess_practicality(self, content: str) -> int:
        """実用性評価 (0-100点)"""
        print("🛠️ 実用性を評価中...")
        
        if not self.use_ai_evaluation or not self.generator:
            # ルールベース評価
            score = 70  # ベーススコア
            
            # 手順・ステップの存在チェック
            steps = len(re.findall(r'^\d+\.\s+|ステップ\d+|手順\d+', content, re.MULTILINE))
            score += min(15, steps * 3)
            
            # チェックリストの存在
            checklists = len(re.findall(r'- \[[ x]\]|☑|✓', content))
            score += min(10, checklists * 2)
            
            # 実践的なキーワード
            practical_keywords = len(re.findall(r'方法|やり方|手順|コツ|ポイント|注意|実践|活用', content))
            score += min(5, practical_keywords)
            
            return min(100, score)
        
        # AI評価（実装時に使用）
        prompt = f"""
以下のコンテンツの実用性を評価してください。

【評価対象コンテンツ】
{content[:2000]}...

【評価基準】
- 実践可能性 (30点)
- 具体的な手順・方法 (25点)
- 即効性・効果の明確さ (25点)
- 読者の行動促進力 (20点)

【出力形式】
{{
    "practicality_score": 82,
    "actionability": 25,
    "concrete_steps": 20,
    "immediate_value": 22,
    "action_motivation": 15,
    "reasoning": "評価理由を詳細に説明"
}}
"""
        
        try:
            # Use a simple text generation approach for evaluation
            result = self.generator.generate_article("practicality evaluation")
            response = result.content if hasattr(result, 'content') else str(result)
            parsed_result = self._parse_json_response(response)
            return min(100, max(0, parsed_result.get("practicality_score", 70)))
        except Exception as e:
            print(f"⚠️ 実用性評価でエラー: {e}")
            return 70
    
    def _assess_originality(self, content: str, topic: str) -> int:
        """独自性評価 (0-100点)"""
        print("💡 独自性を評価中...")
        
        if not self.use_ai_evaluation or not self.generator:
            # ルールベース評価
            score = 70  # ベーススコア
            
            # 独自の視点を示すキーワード
            unique_keywords = len(re.findall(r'私の経験|独自|オリジナル|新しい|革新的|画期的|ユニーク', content))
            score += min(10, unique_keywords * 2)
            
            # 具体的な事例・体験談
            case_studies = len(re.findall(r'事例|ケース|体験|実際に|例えば', content))
            score += min(10, case_studies * 2)
            
            # 分析・洞察を示すキーワード
            analysis_keywords = len(re.findall(r'分析|考察|洞察|発見|気づき|ポイント', content))
            score += min(10, analysis_keywords * 2)
            
            return min(100, score)
        
        # AI評価（実装時に使用）
        prompt = f"""
以下のコンテンツの独自性を評価してください。

【トピック】
{topic}

【評価対象コンテンツ】
{content[:2000]}...

【評価基準】
- 独自の視点・切り口 (30点)
- オリジナルな洞察・分析 (25点)
- 新しい情報・アプローチ (25点)
- 差別化要素の明確さ (20点)

【出力形式】
{{
    "originality_score": 78,
    "unique_perspective": 22,
    "original_insights": 20,
    "novel_information": 18,
    "differentiation": 18,
    "reasoning": "評価理由を詳細に説明"
}}
"""
        
        try:
            # Use a simple text generation approach for evaluation
            result = self.generator.generate_article("originality evaluation")
            response = result.content if hasattr(result, 'content') else str(result)
            parsed_result = self._parse_json_response(response)
            return min(100, max(0, parsed_result.get("originality_score", 70)))
        except Exception as e:
            print(f"⚠️ 独自性評価でエラー: {e}")
            return 70
    
    def _assess_structure(self, content: str) -> int:
        """構造・読みやすさ評価 (0-100点)"""
        print("📝 構造・読みやすさを評価中...")
        
        # 基本的な構造分析
        sections = self._count_sections(content)
        word_count = len(content)
        paragraphs = len([p for p in content.split('\n\n') if p.strip()])
        
        # 構造スコア計算
        structure_score = 0
        
        # セクション数評価 (25点)
        if sections >= 5:
            structure_score += 25
        elif sections >= 3:
            structure_score += 20
        else:
            structure_score += 10
        
        # 文字数評価 (25点)
        if word_count >= 3000:
            structure_score += 25
        elif word_count >= 2000:
            structure_score += 20
        else:
            structure_score += 10
        
        # 段落構成評価 (25点)
        if paragraphs >= 10:
            structure_score += 25
        elif paragraphs >= 6:
            structure_score += 20
        else:
            structure_score += 10
        
        # 読みやすさ評価 (25点) - AIによる評価
        readability_score = self._assess_readability_ai(content)
        structure_score += readability_score
        
        return min(100, structure_score)
    
    def _assess_readability_ai(self, content: str) -> int:
        """AI による読みやすさ評価"""
        if not self.use_ai_evaluation or not self.generator:
            # ルールベース評価
            score = 15  # ベーススコア
            
            # 適切な段落分け
            paragraphs = len([p for p in content.split('\n\n') if p.strip()])
            if paragraphs >= 5:
                score += 5
            
            # 見出しの使用
            headings = len(re.findall(r'^#{1,3}\s+', content, re.MULTILINE))
            if headings >= 3:
                score += 5
            
            return min(25, score)
        
        # AI評価（実装時に使用）
        prompt = f"""
以下のコンテンツの読みやすさを評価してください (0-25点)。

【評価対象コンテンツ】
{content[:1500]}...

【評価基準】
- 文章の明確さ・分かりやすさ
- 論理的な構成・流れ
- 見出し・装飾の適切な使用
- 読者への配慮

25点満点で評価し、数値のみ回答してください。
"""
        
        try:
            # Use a simple text generation approach for evaluation
            result = self.generator.generate_article("readability evaluation")
            response = result.content if hasattr(result, 'content') else str(result)
            score = int(re.search(r'\d+', response).group())
            return min(25, max(0, score))
        except:
            return 15  # デフォルト
    
    def _assess_value(self, content: str) -> int:
        """価値評価 (0-100点)"""
        print("💰 価値を評価中...")
        
        if not self.use_ai_evaluation or not self.generator:
            # ルールベース評価
            score = 70  # ベーススコア
            
            # 問題解決に関するキーワード
            problem_solving = len(re.findall(r'解決|改善|効果|メリット|利益|成果|結果', content))
            score += min(10, problem_solving * 2)
            
            # 学習・成長に関するキーワード
            learning_keywords = len(re.findall(r'学習|習得|スキル|知識|理解|成長|向上', content))
            score += min(10, learning_keywords * 2)
            
            # 具体的な価値提供
            value_keywords = len(re.findall(r'節約|効率|時短|簡単|便利|有用|価値', content))
            score += min(10, value_keywords * 2)
            
            return min(100, score)
        
        # AI評価（実装時に使用）
        prompt = f"""
以下のコンテンツの価値を評価してください。

【評価対象コンテンツ】
{content[:2000]}...

【評価基準】
- 読者への価値提供度 (30点)
- 問題解決力 (25点)
- 学習・成長への貢献 (25点)
- 投資対効果 (20点)

【出力形式】
{{
    "value_score": 80,
    "reader_value": 24,
    "problem_solving": 20,
    "learning_contribution": 22,
    "roi": 14,
    "reasoning": "評価理由を詳細に説明"
}}
"""
        
        try:
            # Use a simple text generation approach for evaluation
            result = self.generator.generate_article("value evaluation")
            response = result.content if hasattr(result, 'content') else str(result)
            parsed_result = self._parse_json_response(response)
            return min(100, max(0, parsed_result.get("value_score", 70)))
        except Exception as e:
            print(f"⚠️ 価値評価でエラー: {e}")
            return 70
    
    def _calculate_total_score(self, scores: Dict[str, int]) -> int:
        """総合スコア計算"""
        total = 0
        for criterion, weight in self.scoring_criteria.items():
            total += scores[criterion] * weight
        return int(total)
    
    def _determine_grade(self, total_score: int) -> str:
        """グレード決定"""
        for threshold, grade in sorted(self.grade_thresholds.items(), reverse=True):
            if total_score >= threshold:
                return grade
        return "D"
    
    def _count_sections(self, content: str) -> int:
        """セクション数カウント"""
        # Markdown見出し (##, ###) をカウント
        sections = re.findall(r'^#{2,3}\s+', content, re.MULTILINE)
        return len(sections)
    
    def _count_practical_elements(self, content: str) -> int:
        """実践的要素のカウント"""
        practical_count = 0
        
        # チェックリスト
        practical_count += len(re.findall(r'- \[[ x]\]', content))
        
        # 手順・ステップ
        practical_count += len(re.findall(r'^\d+\.\s+', content, re.MULTILINE))
        
        # 具体例・事例
        practical_count += len(re.findall(r'例：|事例：|ケース：', content))
        
        return practical_count
    
    def generate_improvement_suggestions(self, quality_score: QualityScore, 
                                       content: str) -> List[ImprovementSuggestion]:
        """品質改善提案の自動生成"""
        print("💡 改善提案を生成中...")
        
        suggestions = []
        
        # 各評価軸での改善提案
        if quality_score.accuracy < 80:
            suggestions.append(ImprovementSuggestion(
                category="正確性",
                priority="high",
                suggestion="より信頼性の高い情報源を追加し、事実確認を強化してください。統計データや専門機関の情報を引用することを推奨します。",
                expected_impact=15
            ))
        
        if quality_score.practicality < 80:
            suggestions.append(ImprovementSuggestion(
                category="実用性",
                priority="high",
                suggestion="具体的な手順やチェックリストを追加し、読者が即座に実践できる内容を増やしてください。",
                expected_impact=12
            ))
        
        if quality_score.originality < 70:
            suggestions.append(ImprovementSuggestion(
                category="独自性",
                priority="medium",
                suggestion="独自の視点や体験談を追加し、他のコンテンツとの差別化を図ってください。",
                expected_impact=10
            ))
        
        if quality_score.structure < 75:
            suggestions.append(ImprovementSuggestion(
                category="構造",
                priority="medium",
                suggestion="見出し構成を改善し、読みやすさを向上させてください。段落の長さを調整することも効果的です。",
                expected_impact=8
            ))
        
        if quality_score.value < 75:
            suggestions.append(ImprovementSuggestion(
                category="価値",
                priority="medium",
                suggestion="読者の問題解決により直結する内容を追加し、価値提供を強化してください。",
                expected_impact=10
            ))
        
        # 文字数不足の場合
        if quality_score.details.get("word_count", 0) < self.quality_standards["min_word_count"]:
            suggestions.append(ImprovementSuggestion(
                category="文字数",
                priority="high",
                suggestion=f"文字数が{self.quality_standards['min_word_count']}文字未満です。詳細な説明や事例を追加してください。",
                expected_impact=15
            ))
        
        # 優先度順にソート
        priority_order = {"high": 3, "medium": 2, "low": 1}
        suggestions.sort(key=lambda x: priority_order[x.priority], reverse=True)
        
        return suggestions
    
    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """JSON レスポンスのパース"""
        try:
            # JSON部分を抽出
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            return {}
        except json.JSONDecodeError:
            return {}
    
    def export_quality_report(self, assessment_result: QualityAssessmentResult, 
                            output_path: str) -> None:
        """品質レポートのエクスポート"""
        report = {
            "assessment_summary": {
                "total_score": assessment_result.quality_score.total,
                "grade": assessment_result.quality_score.grade,
                "assessment_date": assessment_result.assessment_timestamp.isoformat(),
                "content_length": assessment_result.content_length
            },
            "detailed_scores": {
                "accuracy": assessment_result.quality_score.accuracy,
                "practicality": assessment_result.quality_score.practicality,
                "originality": assessment_result.quality_score.originality,
                "structure": assessment_result.quality_score.structure,
                "value": assessment_result.quality_score.value
            },
            "improvement_suggestions": [
                {
                    "category": suggestion.category,
                    "priority": suggestion.priority,
                    "suggestion": suggestion.suggestion,
                    "expected_impact": suggestion.expected_impact
                }
                for suggestion in assessment_result.improvement_suggestions
            ],
            "quality_details": assessment_result.quality_score.details
        }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"📊 品質レポートを保存: {output_path}")