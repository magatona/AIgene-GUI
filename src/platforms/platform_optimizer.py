"""
プラットフォーム別最適化機能

note、ココナラ、Brainの各プラットフォームに最適化されたコンテンツを生成する。
各プラットフォームの特性に合わせたフォーマット、構造、表現を適用する。
"""

import re
import json
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime


@dataclass
class PlatformContent:
    """プラットフォーム最適化されたコンテンツ"""
    title: str                    # 最適化されたタイトル
    content: str                  # 最適化されたコンテンツ
    description: str              # 説明文・概要
    tags: List[str]              # タグ・ハッシュタグ
    price_display: str           # 価格表示
    call_to_action: str          # 行動喚起
    platform_specific: Dict[str, Any]  # プラットフォーム固有データ
    optimization_notes: List[str]       # 最適化メモ


@dataclass
class OptimizationResult:
    """最適化結果"""
    platform: str                        # プラットフォーム名
    optimized_content: PlatformContent   # 最適化されたコンテンツ
    optimization_score: int              # 最適化スコア (0-100)
    applied_optimizations: List[str]     # 適用された最適化
    recommendations: List[str]           # 追加推奨事項
    timestamp: datetime                  # 最適化実行時刻


class PlatformOptimizerBase(ABC):
    """プラットフォーム最適化の基底クラス"""
    
    def __init__(self, platform_name: str):
        self.platform_name = platform_name
        self.optimization_rules = self._load_optimization_rules()
    
    @abstractmethod
    def optimize_content(self, content: str, title: str, 
                        price: int = None, **kwargs) -> OptimizationResult:
        """コンテンツの最適化"""
        pass
    
    @abstractmethod
    def _load_optimization_rules(self) -> Dict[str, Any]:
        """最適化ルールの読み込み"""
        pass
    
    def _calculate_optimization_score(self, content: str, 
                                    applied_optimizations: List[str]) -> int:
        """最適化スコアの計算"""
        base_score = 50
        
        # 適用された最適化の数に基づくスコア
        optimization_bonus = min(len(applied_optimizations) * 10, 40)
        
        # コンテンツの基本品質チェック
        quality_bonus = 0
        if len(content) >= 2000:
            quality_bonus += 5
        if content.count('\n\n') >= 5:  # 段落数
            quality_bonus += 5
        
        return min(100, base_score + optimization_bonus + quality_bonus)


class NoteOptimizer(PlatformOptimizerBase):
    """note向け最適化"""
    
    def __init__(self):
        super().__init__("note")
    
    def _load_optimization_rules(self) -> Dict[str, Any]:
        """note向け最適化ルール"""
        return {
            "max_title_length": 100,
            "recommended_sections": ["はじめに", "本文", "まとめ"],
            "markdown_features": ["見出し", "リスト", "引用", "太字"],
            "engagement_elements": ["スキ", "フォロー", "コメント"],
            "content_structure": {
                "introduction_ratio": 0.1,
                "main_content_ratio": 0.8,
                "conclusion_ratio": 0.1
            }
        }
    
    def optimize_content(self, content: str, title: str, 
                        price: int = None, **kwargs) -> OptimizationResult:
        """note向けコンテンツ最適化"""
        print(f"📝 note向けコンテンツ最適化を開始...")
        
        applied_optimizations = []
        
        # タイトル最適化
        optimized_title = self._optimize_title(title)
        if optimized_title != title:
            applied_optimizations.append("タイトル最適化")
        
        # コンテンツ構造最適化
        optimized_content = self._optimize_content_structure(content)
        applied_optimizations.append("コンテンツ構造最適化")
        
        # Markdown最適化
        optimized_content = self._optimize_markdown(optimized_content)
        applied_optimizations.append("Markdown最適化")
        
        # エンゲージメント要素追加
        optimized_content = self._add_engagement_elements(optimized_content)
        applied_optimizations.append("エンゲージメント要素追加")
        
        # 価格表示の最適化
        price_display = self._format_price_display(price) if price else ""
        
        # タグ生成
        tags = self._generate_tags(optimized_content, title)
        
        # 説明文生成
        description = self._generate_description(optimized_content)
        
        # CTA生成
        call_to_action = self._generate_call_to_action(price)
        
        # プラットフォーム固有データ
        platform_specific = {
            "hashtags": self._generate_hashtags(tags),
            "reading_time": self._estimate_reading_time(optimized_content),
            "engagement_score": self._calculate_engagement_potential(optimized_content)
        }
        
        # 最適化メモ
        optimization_notes = [
            "noteの読みやすさを重視した構造に調整",
            "Markdownフォーマットを活用した視覚的な改善",
            "読者エンゲージメントを促進する要素を追加"
        ]
        
        # 追加推奨事項
        recommendations = self._generate_recommendations(optimized_content, price)
        
        # 最適化スコア計算
        optimization_score = self._calculate_optimization_score(
            optimized_content, applied_optimizations
        )
        
        platform_content = PlatformContent(
            title=optimized_title,
            content=optimized_content,
            description=description,
            tags=tags,
            price_display=price_display,
            call_to_action=call_to_action,
            platform_specific=platform_specific,
            optimization_notes=optimization_notes
        )
        
        result = OptimizationResult(
            platform="note",
            optimized_content=platform_content,
            optimization_score=optimization_score,
            applied_optimizations=applied_optimizations,
            recommendations=recommendations,
            timestamp=datetime.now()
        )
        
        print(f"✅ note向け最適化完了 - スコア: {optimization_score}/100")
        return result
    
    def _optimize_title(self, title: str) -> str:
        """タイトル最適化"""
        # 文字数制限
        if len(title) > self.optimization_rules["max_title_length"]:
            title = title[:self.optimization_rules["max_title_length"]-3] + "..."
        
        # noteで人気のキーワードを追加
        popular_keywords = ["完全ガイド", "実践", "初心者向け", "プロが教える", "秘訣"]
        
        # キーワードが含まれていない場合は追加を検討
        if not any(keyword in title for keyword in popular_keywords):
            if "ガイド" in title or "方法" in title:
                title = title.replace("ガイド", "完全ガイド").replace("方法", "実践方法")
        
        return title
    
    def _optimize_content_structure(self, content: str) -> str:
        """コンテンツ構造最適化"""
        lines = content.split('\n')
        optimized_lines = []
        
        # 導入部の確認・追加
        if not content.startswith("## はじめに"):
            intro = self._generate_introduction()
            optimized_lines.extend(intro.split('\n'))
            optimized_lines.append("")
        
        # 既存コンテンツの処理
        for line in lines:
            optimized_lines.append(line)
        
        # まとめ部の確認・追加
        if "## まとめ" not in content:
            conclusion = self._generate_conclusion()
            optimized_lines.append("")
            optimized_lines.extend(conclusion.split('\n'))
        
        return '\n'.join(optimized_lines)
    
    def _optimize_markdown(self, content: str) -> str:
        """Markdown最適化"""
        # 見出しレベルの調整
        content = re.sub(r'^# ', '## ', content, flags=re.MULTILINE)
        
        # リストの改善
        content = re.sub(r'^- ', '• ', content, flags=re.MULTILINE)
        
        # 重要な部分の強調
        important_patterns = [
            (r'(重要|ポイント|注意)[:：]', r'**\1:**'),
            (r'(結論|まとめ)[:：]', r'**\1:**')
        ]
        
        for pattern, replacement in important_patterns:
            content = re.sub(pattern, replacement, content)
        
        return content
    
    def _add_engagement_elements(self, content: str) -> str:
        """エンゲージメント要素追加"""
        # 記事末尾にエンゲージメント促進要素を追加
        engagement_footer = """

---

💡 **この記事が役に立ったら、ぜひスキ❤️をお願いします！**

🔔 **フォローしていただくと、最新の有益な情報をお届けします**

💬 **ご質問やご感想があれば、コメントでお聞かせください**

📢 **SNSでのシェアも大歓迎です！**
"""
        
        return content + engagement_footer
    
    def _format_price_display(self, price: int) -> str:
        """価格表示フォーマット"""
        if not price:
            return ""
        
        return f"""
## 💰 価格について

**この記事の価格: {price}円**

この価格で得られる価値：
• 実践的なノウハウ
• 具体的な手順・チェックリスト
• 他では得られない独自の洞察
• 即座に活用できる実用的な情報
"""
    
    def _generate_tags(self, content: str, title: str) -> List[str]:
        """タグ生成"""
        # コンテンツから重要なキーワードを抽出
        keywords = []
        
        # タイトルからキーワード抽出
        title_keywords = re.findall(r'[ァ-ヶー]+|[a-zA-Z]+', title)
        keywords.extend(title_keywords[:3])
        
        # コンテンツから頻出キーワード抽出
        content_keywords = re.findall(r'[ァ-ヶー]{2,}|[a-zA-Z]{3,}', content)
        keyword_freq = {}
        for keyword in content_keywords:
            keyword_freq[keyword] = keyword_freq.get(keyword, 0) + 1
        
        # 頻出上位キーワードを追加
        sorted_keywords = sorted(keyword_freq.items(), key=lambda x: x[1], reverse=True)
        keywords.extend([kw[0] for kw in sorted_keywords[:5]])
        
        # 一般的なタグを追加
        general_tags = ["ノウハウ", "実践", "ガイド", "初心者", "効率化"]
        keywords.extend(general_tags[:3])
        
        # 重複除去と制限
        unique_tags = list(dict.fromkeys(keywords))[:10]
        
        return unique_tags
    
    def _generate_description(self, content: str) -> str:
        """説明文生成"""
        # 最初の段落から説明文を生成
        first_paragraph = content.split('\n\n')[0]
        
        # Markdownを除去
        description = re.sub(r'[#*`]', '', first_paragraph)
        
        # 文字数制限
        if len(description) > 150:
            description = description[:147] + "..."
        
        return description
    
    def _generate_call_to_action(self, price: int) -> str:
        """行動喚起生成"""
        if price:
            return f"今すぐ{price}円で実践的なノウハウを手に入れよう！"
        else:
            return "今すぐ読んで、あなたのスキルアップに役立てよう！"
    
    def _generate_hashtags(self, tags: List[str]) -> List[str]:
        """ハッシュタグ生成"""
        return [f"#{tag}" for tag in tags[:5]]
    
    def _estimate_reading_time(self, content: str) -> int:
        """読了時間推定（分）"""
        # 日本語の平均読書速度: 400-600文字/分
        char_count = len(content)
        reading_time = max(1, char_count // 500)
        return reading_time
    
    def _calculate_engagement_potential(self, content: str) -> int:
        """エンゲージメント潜在力計算"""
        score = 50
        
        # 質問形式の有無
        if '？' in content or '?' in content:
            score += 10
        
        # 具体例の有無
        if '例：' in content or '事例' in content:
            score += 10
        
        # 行動促進の有無
        action_words = ['実践', '試して', '活用', '使って', 'やってみ']
        if any(word in content for word in action_words):
            score += 10
        
        # 視覚的要素の有無
        if '##' in content and '•' in content:
            score += 10
        
        return min(100, score)
    
    def _generate_introduction(self) -> str:
        """導入部生成"""
        return """## はじめに

この記事では、実践的で価値のある情報をお届けします。
最後まで読んでいただくことで、具体的な成果を得られるよう構成しています。"""
    
    def _generate_conclusion(self) -> str:
        """まとめ部生成"""
        return """## まとめ

本記事でお伝えした内容を実践することで、確実に成果を得ることができます。
ぜひ今日から取り組んでみてください。

何かご質問があれば、コメントでお気軽にお聞かせください！"""
    
    def _generate_recommendations(self, content: str, price: int) -> List[str]:
        """追加推奨事項生成"""
        recommendations = []
        
        # 文字数チェック
        if len(content) < 2000:
            recommendations.append("より詳細な説明や事例を追加することで価値を向上できます")
        
        # 価格設定チェック
        if price and price < 300:
            recommendations.append("コンテンツの価値に対して価格が低い可能性があります")
        
        # 構造チェック
        if content.count('##') < 3:
            recommendations.append("より多くのセクションに分けることで読みやすさが向上します")
        
        # エンゲージメント要素チェック
        if 'スキ' not in content:
            recommendations.append("読者のエンゲージメントを促進する要素を追加できます")
        
        return recommendations


class CoconalaOptimizer(PlatformOptimizerBase):
    """ココナラ向け最適化"""
    
    def __init__(self):
        super().__init__("coconala")
    
    def _load_optimization_rules(self) -> Dict[str, Any]:
        """ココナラ向け最適化ルール"""
        return {
            "service_title_length": 60,
            "description_length": 1000,
            "required_sections": ["サービス内容", "提供内容", "よくある質問", "注意事項"],
            "faq_min_items": 3,
            "benefits_focus": True
        }
    
    def optimize_content(self, content: str, title: str, 
                        price: int = None, **kwargs) -> OptimizationResult:
        """ココナラ向けコンテンツ最適化"""
        print(f"🛒 ココナラ向けコンテンツ最適化を開始...")
        
        applied_optimizations = []
        
        # サービスタイトル最適化
        optimized_title = self._optimize_service_title(title)
        if optimized_title != title:
            applied_optimizations.append("サービスタイトル最適化")
        
        # サービス説明文形式に変換
        optimized_content = self._convert_to_service_format(content)
        applied_optimizations.append("サービス説明文形式変換")
        
        # FAQ追加
        optimized_content = self._add_faq_section(optimized_content)
        applied_optimizations.append("FAQ追加")
        
        # 特典・付加価値追加
        optimized_content = self._add_bonus_content(optimized_content)
        applied_optimizations.append("特典・付加価値追加")
        
        # 価格表示最適化
        price_display = self._format_service_price(price) if price else ""
        
        # サービスタグ生成
        tags = self._generate_service_tags(content, title)
        
        # サービス説明生成
        description = self._generate_service_description(content)
        
        # CTA生成
        call_to_action = self._generate_service_cta(price)
        
        # プラットフォーム固有データ
        platform_specific = {
            "service_category": self._determine_service_category(content),
            "delivery_days": self._estimate_delivery_days(),
            "revision_count": 1,
            "service_benefits": self._extract_service_benefits(content)
        }
        
        # 最適化メモ
        optimization_notes = [
            "ココナラのサービス販売形式に最適化",
            "購入者の疑問を解消するFAQを追加",
            "サービスの価値を明確に伝える構成に調整"
        ]
        
        # 追加推奨事項
        recommendations = self._generate_service_recommendations(optimized_content, price)
        
        # 最適化スコア計算
        optimization_score = self._calculate_optimization_score(
            optimized_content, applied_optimizations
        )
        
        platform_content = PlatformContent(
            title=optimized_title,
            content=optimized_content,
            description=description,
            tags=tags,
            price_display=price_display,
            call_to_action=call_to_action,
            platform_specific=platform_specific,
            optimization_notes=optimization_notes
        )
        
        result = OptimizationResult(
            platform="coconala",
            optimized_content=platform_content,
            optimization_score=optimization_score,
            applied_optimizations=applied_optimizations,
            recommendations=recommendations,
            timestamp=datetime.now()
        )
        
        print(f"✅ ココナラ向け最適化完了 - スコア: {optimization_score}/100")
        return result
    
    def _optimize_service_title(self, title: str) -> str:
        """サービスタイトル最適化"""
        # 文字数制限
        max_length = self.optimization_rules["service_title_length"]
        if len(title) > max_length:
            title = title[:max_length-3] + "..."
        
        # ココナラで効果的なキーワードを追加
        effective_keywords = ["プロが", "現役", "実践的", "即効性", "完全サポート"]
        
        # キーワードが含まれていない場合は追加
        if not any(keyword in title for keyword in effective_keywords):
            if "ガイド" in title:
                title = "プロが教える" + title
            elif "方法" in title:
                title = title.replace("方法", "実践的方法")
        
        return title
    
    def _convert_to_service_format(self, content: str) -> str:
        """サービス説明文形式に変換"""
        service_content = f"""## 📋 サービス内容

{content}

## 🎁 このサービスで得られるもの

• 実践的で即効性のあるノウハウ
• 具体的な手順とチェックリスト
• 他では得られない独自の洞察
• 購入後のフォローアップサポート

## 📞 サポート内容

• 内容に関するご質問への回答（購入後1週間）
• 実践時の疑問点の解消
• 追加のアドバイス提供

## ⏰ 納期について

• 購入後、即座にコンテンツをお渡しします
• 追加のご質問には24時間以内に回答します
"""
        return service_content
    
    def _add_faq_section(self, content: str) -> str:
        """FAQ追加"""
        faq_section = """

## ❓ よくある質問

**Q: このサービスはすぐに効果が出ますか？**
A: 内容を実践していただければ、短期間で効果を実感していただけます。

**Q: 初心者でも理解できる内容ですか？**
A: はい、初心者の方にも分かりやすく解説していますので、安心してご利用ください。

**Q: 追加料金は発生しますか？**
A: いいえ、表示価格以外の追加料金は一切発生しません。

**Q: 返金保証はありますか？**
A: 内容にご満足いただけない場合は、購入後3日以内であれば返金対応いたします。

**Q: 商用利用は可能ですか？**
A: はい、個人・法人問わず商用利用していただけます。
"""
        return content + faq_section
    
    def _add_bonus_content(self, content: str) -> str:
        """特典・付加価値追加"""
        bonus_section = """

## 🎁 特典・付加価値

### 特典1: 実践チェックリスト
すぐに実行できるチェックリスト形式の資料を提供

### 特典2: 質問サポート
購入後1週間、内容に関するご質問にお答えします

### 特典3: アップデート情報
新しい情報や手法が見つかった場合、無料でお知らせします

### 特典4: 関連資料
実践に役立つ補助資料やテンプレートを提供
"""
        return content + bonus_section
    
    def _format_service_price(self, price: int) -> str:
        """サービス価格フォーマット"""
        if not price:
            return ""
        
        return f"""
## 💰 料金・価格

**サービス価格: {price}円**

この価格に含まれるもの：
• メインコンテンツ（{price}円相当）
• 実践チェックリスト（無料特典）
• 1週間の質問サポート（無料特典）
• 関連資料・テンプレート（無料特典）

**総額{price + 500}円相当のサービスを{price}円でご提供！**
"""
    
    def _generate_service_tags(self, content: str, title: str) -> List[str]:
        """サービスタグ生成"""
        tags = []
        
        # ココナラで人気のカテゴリタグ
        category_tags = ["ビジネス", "副業", "スキルアップ", "効率化", "ノウハウ"]
        tags.extend(category_tags[:3])
        
        # コンテンツ特有のタグ
        if "AI" in content or "AI" in title:
            tags.append("AI活用")
        if "ブログ" in content or "ブログ" in title:
            tags.append("ブログ運営")
        if "マーケティング" in content or "マーケティング" in title:
            tags.append("マーケティング")
        
        # 対象者タグ
        target_tags = ["初心者歓迎", "プロ向け", "実践的"]
        tags.extend(target_tags[:2])
        
        return tags[:8]  # ココナラのタグ制限
    
    def _generate_service_description(self, content: str) -> str:
        """サービス説明生成"""
        # 最初の部分から要約を生成
        summary = content[:200]
        summary = re.sub(r'[#*`]', '', summary)
        
        description = f"""実践的で即効性のあるノウハウを提供します。

{summary}...

【このサービスの特徴】
• 即座に実践可能な内容
• 具体的な手順とチェックリスト付き
• 購入後のサポート付き
• 初心者から上級者まで対応

お気軽にご相談ください！"""
        
        return description[:1000]  # ココナラの説明文制限
    
    def _generate_service_cta(self, price: int) -> str:
        """サービス向けCTA生成"""
        if price:
            return f"今すぐ{price}円で実践的なノウハウを手に入れて、成果を出しましょう！"
        else:
            return "今すぐご購入いただき、あなたの目標達成をサポートします！"
    
    def _determine_service_category(self, content: str) -> str:
        """サービスカテゴリ判定"""
        if "ビジネス" in content or "マーケティング" in content:
            return "ビジネス・マーケティング"
        elif "AI" in content or "プログラミング" in content:
            return "IT・プログラミング"
        elif "ブログ" in content or "ライティング" in content:
            return "ライティング・記事作成"
        else:
            return "その他"
    
    def _estimate_delivery_days(self) -> int:
        """納期推定"""
        return 1  # デジタルコンテンツなので即日納品
    
    def _extract_service_benefits(self, content: str) -> List[str]:
        """サービスメリット抽出"""
        benefits = [
            "即座に実践可能な具体的ノウハウ",
            "時間とコストの大幅な節約",
            "他では得られない独自の洞察",
            "購入後のサポート付き"
        ]
        
        # コンテンツから追加メリットを抽出
        if "効率" in content:
            benefits.append("作業効率の大幅向上")
        if "収益" in content or "稼ぐ" in content:
            benefits.append("収益向上の実現")
        
        return benefits[:5]
    
    def _generate_service_recommendations(self, content: str, price: int) -> List[str]:
        """サービス向け推奨事項"""
        recommendations = []
        
        if "FAQ" not in content:
            recommendations.append("よくある質問セクションを追加することで購入率が向上します")
        
        if price and price > 500:
            recommendations.append("高価格帯のため、より多くの特典や保証を追加することを推奨します")
        
        if len(content) < 1500:
            recommendations.append("サービス内容をより詳細に説明することで信頼性が向上します")
        
        return recommendations


class BrainOptimizer(PlatformOptimizerBase):
    """Brain向け最適化"""
    
    def __init__(self):
        super().__init__("brain")
    
    def _load_optimization_rules(self) -> Dict[str, Any]:
        """Brain向け最適化ルール"""
        return {
            "title_keywords": ["攻略", "完全版", "限定", "秘密", "裏技"],
            "free_content_ratio": 0.3,
            "paid_content_ratio": 0.7,
            "chapter_structure": True,
            "teaser_content": True
        }
    
    def optimize_content(self, content: str, title: str, 
                        price: int = None, **kwargs) -> OptimizationResult:
        """Brain向けコンテンツ最適化"""
        print(f"🧠 Brain向けコンテンツ最適化を開始...")
        
        applied_optimizations = []
        
        # タイトル最適化
        optimized_title = self._optimize_brain_title(title)
        if optimized_title != title:
            applied_optimizations.append("Brainタイトル最適化")
        
        # 章立て構造化
        optimized_content = self._create_chapter_structure(content)
        applied_optimizations.append("章立て構造化")
        
        # 有料部分区切り追加
        optimized_content = self._add_paid_content_separator(optimized_content)
        applied_optimizations.append("有料部分区切り追加")
        
        # ティーザーコンテンツ追加
        optimized_content = self._add_teaser_content(optimized_content)
        applied_optimizations.append("ティーザーコンテンツ追加")
        
        # 価格表示最適化
        price_display = self._format_brain_price(price) if price else ""
        
        # Brainタグ生成
        tags = self._generate_brain_tags(content, title)
        
        # 説明文生成
        description = self._generate_brain_description(content)
        
        # CTA生成
        call_to_action = self._generate_brain_cta(price)
        
        # プラットフォーム固有データ
        platform_specific = {
            "free_preview_ratio": 30,
            "chapter_count": self._count_chapters(optimized_content),
            "content_type": "ノウハウ・教材",
            "target_audience": self._determine_target_audience(content)
        }
        
        # 最適化メモ
        optimization_notes = [
            "Brainの有料コンテンツ形式に最適化",
            "無料部分と有料部分を明確に区分",
            "購入意欲を高めるティーザー要素を追加"
        ]
        
        # 追加推奨事項
        recommendations = self._generate_brain_recommendations(optimized_content, price)
        
        # 最適化スコア計算
        optimization_score = self._calculate_optimization_score(
            optimized_content, applied_optimizations
        )
        
        platform_content = PlatformContent(
            title=optimized_title,
            content=optimized_content,
            description=description,
            tags=tags,
            price_display=price_display,
            call_to_action=call_to_action,
            platform_specific=platform_specific,
            optimization_notes=optimization_notes
        )
        
        result = OptimizationResult(
            platform="brain",
            optimized_content=platform_content,
            optimization_score=optimization_score,
            applied_optimizations=applied_optimizations,
            recommendations=recommendations,
            timestamp=datetime.now()
        )
        
        print(f"✅ Brain向け最適化完了 - スコア: {optimization_score}/100")
        return result
    
    def _optimize_brain_title(self, title: str) -> str:
        """Brainタイトル最適化"""
        # Brainで効果的なキーワード
        brain_keywords = self.optimization_rules["title_keywords"]
        
        # キーワードが含まれていない場合は追加
        if not any(keyword in title for keyword in brain_keywords):
            if "ガイド" in title:
                title = title.replace("ガイド", "完全攻略ガイド")
            elif "方法" in title:
                title = title.replace("方法", "秘密の方法")
            else:
                title = "【限定公開】" + title
        
        return title
    
    def _create_chapter_structure(self, content: str) -> str:
        """章立て構造作成"""
        lines = content.split('\n')
        structured_lines = []
        chapter_count = 1
        
        # 導入部
        structured_lines.append("# 📖 目次・構成")
        structured_lines.append("")
        structured_lines.append("この教材は以下の構成になっています：")
        structured_lines.append("")
        
        # 既存の見出しを章に変換
        for line in lines:
            if line.startswith('## '):
                # 章番号を追加
                chapter_title = line.replace('## ', '')
                structured_lines.append(f"## 第{chapter_count}章: {chapter_title}")
                chapter_count += 1
            else:
                structured_lines.append(line)
        
        return '\n'.join(structured_lines)
    
    def _add_paid_content_separator(self, content: str) -> str:
        """有料部分区切り追加"""
        lines = content.split('\n')
        modified_lines = []
        chapter_count = 0
        
        for line in lines:
            if line.startswith('## 第') and '章' in line:
                chapter_count += 1
                
                # 最初の章の後に有料区切りを追加
                if chapter_count == 2:
                    modified_lines.append(line)
                    modified_lines.append("")
                    modified_lines.append("---")
                    modified_lines.append("🔒 **ここから有料部分です**")
                    modified_lines.append("---")
                    modified_lines.append("")
                    modified_lines.append("💡 **有料部分では以下の内容をお伝えします：**")
                    modified_lines.append("• より具体的な実践方法")
                    modified_lines.append("• 実際の事例とケーススタディ")
                    modified_lines.append("• 成功のための秘訣とコツ")
                    modified_lines.append("• よくある失敗パターンと対策")
                    modified_lines.append("")
                else:
                    modified_lines.append(line)
            else:
                modified_lines.append(line)
        
        return '\n'.join(modified_lines)
    
    def _add_teaser_content(self, content: str) -> str:
        """ティーザーコンテンツ追加"""
        teaser = """
# 🎯 この教材で得られる成果

この教材を最後まで読み、実践していただくことで：

✅ **具体的な成果1**: 短期間で目に見える結果を実現
✅ **具体的な成果2**: 効率的な作業プロセスを確立
✅ **具体的な成果3**: 継続的な改善サイクルを構築

## 💎 なぜこの教材が特別なのか

• **実践者の声**: 実際に成果を出した人の体験談
• **独自ノウハウ**: 他では得られない特別な手法
• **即効性**: すぐに実践できる具体的な内容

---

"""
        
        return teaser + content
    
    def _format_brain_price(self, price: int) -> str:
        """Brain価格フォーマット"""
        if not price:
            return ""
        
        return f"""
## 💰 価格設定について

**この教材の価格: {price}円**

### なぜこの価格なのか？

• 通常のコンサルティングなら{price * 10}円相当の内容
• 実践すれば{price}円以上の価値を短期間で回収可能
• 一度購入すれば永続的に活用できる資産

### 🎁 今だけの特典

• 購入者限定のフォローアップ情報
• 質問・相談への個別回答
• アップデート版の無料提供
"""
    
    def _generate_brain_tags(self, content: str, title: str) -> List[str]:
        """Brainタグ生成"""
        tags = []
        
        # Brainで人気のタグ
        popular_tags = ["ノウハウ", "攻略法", "秘訣", "実践", "効率化"]
        tags.extend(popular_tags[:3])
        
        # コンテンツ特有のタグ
        if "副業" in content or "副業" in title:
            tags.append("副業")
        if "投資" in content or "投資" in title:
            tags.append("投資")
        if "ビジネス" in content or "ビジネス" in title:
            tags.append("ビジネス")
        
        # レベル別タグ
        if "初心者" in content:
            tags.append("初心者向け")
        elif "上級" in content or "プロ" in content:
            tags.append("上級者向け")
        
        return tags[:6]
    
    def _generate_brain_description(self, content: str) -> str:
        """Brain説明文生成"""
        description = f"""🔥 限定公開！実践的ノウハウ教材

この教材では、他では得られない独自の手法を公開しています。

【内容の一部】
• 具体的な実践方法
• 成功事例とケーススタディ  
• よくある失敗パターンと対策
• 継続的な成果を出すコツ

【こんな方におすすめ】
• 効率的に成果を出したい方
• 具体的な手法を知りたい方
• 実践的なノウハウを求める方

今すぐ実践して、あなたも成果を手に入れてください！"""
        
        return description
    
    def _generate_brain_cta(self, price: int) -> str:
        """Brain向けCTA生成"""
        if price:
            return f"🔥 今すぐ{price}円で限定ノウハウを手に入れて、ライバルに差をつけよう！"
        else:
            return "🔥 今すぐ購入して、あなたも成功者の仲間入りを果たそう！"
    
    def _count_chapters(self, content: str) -> int:
        """章数カウント"""
        return len(re.findall(r'## 第\d+章', content))
    
    def _determine_target_audience(self, content: str) -> str:
        """対象読者判定"""
        if "初心者" in content:
            return "初心者・入門者"
        elif "上級" in content or "プロ" in content:
            return "上級者・専門家"
        else:
            return "中級者・一般"
    
    def _generate_brain_recommendations(self, content: str, price: int) -> List[str]:
        """Brain向け推奨事項"""
        recommendations = []
        
        if "有料部分" not in content:
            recommendations.append("有料部分の区切りを明確にすることで購入率が向上します")
        
        if price and price < 500:
            recommendations.append("Brainでは500円以上の価格設定が一般的です")
        
        chapter_count = self._count_chapters(content)
        if chapter_count < 3:
            recommendations.append("より多くの章に分けることで価値を高められます")
        
        if "事例" not in content:
            recommendations.append("具体的な事例を追加することで説得力が向上します")
        
        return recommendations


class PlatformOptimizer:
    """プラットフォーム最適化メインクラス"""
    
    def __init__(self):
        self.optimizers = {
            "note": NoteOptimizer(),
            "coconala": CoconalaOptimizer(),
            "brain": BrainOptimizer()
        }
    
    def optimize_for_platform(self, platform: str, content: str, title: str, 
                            price: int = None, **kwargs) -> OptimizationResult:
        """指定プラットフォーム向け最適化"""
        if platform not in self.optimizers:
            raise ValueError(f"サポートされていないプラットフォーム: {platform}")
        
        optimizer = self.optimizers[platform]
        return optimizer.optimize_content(content, title, price, **kwargs)
    
    def optimize_for_all_platforms(self, content: str, title: str, 
                                 price: int = None, **kwargs) -> Dict[str, OptimizationResult]:
        """全プラットフォーム向け最適化"""
        results = {}
        
        for platform_name, optimizer in self.optimizers.items():
            try:
                result = optimizer.optimize_content(content, title, price, **kwargs)
                results[platform_name] = result
            except Exception as e:
                print(f"⚠️ {platform_name}向け最適化でエラー: {e}")
                # エラーが発生した場合はスキップ
                continue
        
        return results
    
    def get_supported_platforms(self) -> List[str]:
        """サポートされているプラットフォーム一覧"""
        return list(self.optimizers.keys())
    
    def export_optimization_report(self, results: Dict[str, OptimizationResult], 
                                 output_path: str) -> None:
        """最適化レポートの出力"""
        report = {
            "optimization_timestamp": datetime.now().isoformat(),
            "platforms": {}
        }
        
        for platform, result in results.items():
            report["platforms"][platform] = {
                "optimization_score": result.optimization_score,
                "applied_optimizations": result.applied_optimizations,
                "recommendations": result.recommendations,
                "platform_specific": result.optimized_content.platform_specific,
                "title": result.optimized_content.title,
                "description": result.optimized_content.description,
                "tags": result.optimized_content.tags,
                "price_display": result.optimized_content.price_display,
                "call_to_action": result.optimized_content.call_to_action
            }
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"📊 最適化レポートを保存: {output_path}")