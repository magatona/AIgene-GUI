#!/usr/bin/env python3
"""
最新AIモデル情報ヘルパー

記事生成時に最新モデル情報を自然に含めるためのユーティリティ
"""

from datetime import datetime
from typing import Dict, List, Optional

class ModelInfoHelper:
    """最新AIモデル情報管理クラス"""
    
    # 最新モデル情報（2025年10月時点）
    LATEST_MODELS = {
        "gpt": {
            "name": "GPT-5",
            "release_date": "2025年初頭（予定）",
            "key_features": [
                "マルチモーダル対応の大幅強化",
                "推論能力の飛躍的向上",
                "より長いコンテキスト処理",
                "エネルギー効率の改善"
            ],
            "context_length": "200K+ tokens（予定）",
            "capabilities": "テキスト、画像、音声、動画の統合処理"
        },
        "claude": {
            "name": "Claude Sonnet 4.5",
            "model_id": "claude-sonnet-4-5-20250929",
            "release_date": "2025年9月",
            "key_features": [
                "コード生成能力の大幅向上",
                "数学・論理推論の強化",
                "より自然な日本語対応",
                "長文理解の精度向上"
            ],
            "context_length": "200K tokens",
            "capabilities": "高度な推論、コード生成、創作支援"
        },
        "gemini": {
            "name": "Gemini 2.5 Pro",
            "release_date": "2025年前半",
            "key_features": [
                "マルチモーダル統合の進化",
                "リアルタイム処理能力",
                "Google検索との深い統合",
                "効率的なトークン使用"
            ],
            "context_length": "2M tokens",
            "capabilities": "検索統合、リアルタイム分析、マルチモーダル処理"
        }
    }
    
    @classmethod
    def get_model_context_for_article(cls, topic: str, provider: str = None) -> Optional[str]:
        """
        記事トピックに基づいて、関連する最新モデル情報を返す
        
        Args:
            topic: 記事のトピック
            provider: 指定されたプロバイダー（None の場合は自動判定）
            
        Returns:
            最新モデル情報のコンテキスト文字列（関連性がない場合はNone）
        """
        topic_lower = topic.lower()
        
        # AIモデル関連のキーワードをチェック
        ai_keywords = [
            "gpt", "claude", "gemini", "chatgpt", "ai", "人工知能", "機械学習", 
            "言語モデル", "llm", "生成ai", "対話ai", "最新", "2025", "モデル"
        ]
        
        # トピックにAI関連キーワードが含まれているかチェック
        if not any(keyword in topic_lower for keyword in ai_keywords):
            return None
        
        # プロバイダー指定がある場合はそれを優先
        if provider:
            provider_key = cls._get_provider_key(provider)
            if provider_key and provider_key in cls.LATEST_MODELS:
                return cls._format_model_info(cls.LATEST_MODELS[provider_key])
        
        # トピックから関連するモデルを推定
        if any(word in topic_lower for word in ["gpt", "chatgpt", "openai"]):
            return cls._format_model_info(cls.LATEST_MODELS["gpt"])
        elif any(word in topic_lower for word in ["claude", "anthropic"]):
            return cls._format_model_info(cls.LATEST_MODELS["claude"])
        elif any(word in topic_lower for word in ["gemini", "google", "bard"]):
            return cls._format_model_info(cls.LATEST_MODELS["gemini"])
        
        # 一般的なAI記事の場合は、最も話題性の高いモデルを紹介
        return cls._format_general_ai_context()
    
    @classmethod
    def _get_provider_key(cls, provider: str) -> Optional[str]:
        """プロバイダー名からキーを取得"""
        provider_mapping = {
            "gpt5": "gpt",
            "openai": "gpt",
            "claude4": "claude",
            "claude": "claude",
            "anthropic": "claude",
            "gemini": "gemini",
            "google": "gemini"
        }
        return provider_mapping.get(provider.lower())
    
    @classmethod
    def _format_model_info(cls, model_info: Dict) -> str:
        """モデル情報を自然な文章形式にフォーマット"""
        features_text = "、".join(model_info["key_features"][:2])  # 最初の2つの特徴のみ
        
        return f"""
【最新AI情報】
{model_info['name']}（{model_info['release_date']}リリース）は、{features_text}などの革新的な機能を搭載し、
{model_info['context_length']}の処理能力で{model_info['capabilities']}を実現しています。
"""
    
    @classmethod
    def _format_general_ai_context(cls) -> str:
        """一般的なAI記事用のコンテキスト"""
        return f"""
【2025年AI最新動向】
2025年は生成AIの大きな転換点となっており、GPT-5、Claude Sonnet 4.5、Gemini 2.5 Proなどの
次世代モデルが相次いで登場し、マルチモーダル対応や推論能力の飛躍的向上を実現しています。
"""
    
    @classmethod
    def should_include_model_info(cls, topic: str) -> bool:
        """
        トピックに最新モデル情報を含めるべきかを判定
        
        Args:
            topic: 記事のトピック
            
        Returns:
            True if モデル情報を含めるべき
        """
        topic_lower = topic.lower()
        
        # AI関連キーワードが必須
        ai_keywords = ["ai", "gpt", "claude", "gemini", "人工知能", "言語モデル", "生成ai", "chatgpt"]
        has_ai_keyword = any(keyword in topic_lower for keyword in ai_keywords)
        
        if not has_ai_keyword:
            return False
        
        # 明示的にAIモデルについて言及している場合
        explicit_keywords = [
            "最新", "2025", "新しい", "アップデート", "リリース", "発表",
            "比較", "性能", "機能", "進化", "革新", "動向", "トレンド"
        ]
        
        has_explicit_keyword = any(keyword in topic_lower for keyword in explicit_keywords)
        
        return has_ai_keyword and has_explicit_keyword