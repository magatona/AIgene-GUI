#!/usr/bin/env python3
"""
Gemini商品推薦システム

Google Geminiを使用した商品推薦システム
"""

import os
import logging
import requests
import json
from typing import Dict, Any, List, Optional
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

class GeminiProductRecommender:
    """Gemini商品推薦クラス"""
    
    def __init__(self):
        """初期化"""
        self.api_key = os.getenv('GEMINI_API_KEY')
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY環境変数が設定されていません")
        
        # フォールバックモデルのリスト
        self.model_names = [
            "gemini-3-pro-preview",     # 最新のGemini 3 Pro Preview
            "gemini-2.5-pro",           # 安定版Gemini 2.5 Pro（フォールバック）
            "gemini-2.5-flash",         # 最新の安定版Gemini Flashモデル
            "gemini-pro-latest"         # 最新のGemini Proリリース
        ]
        
        # 現在使用中のモデル名
        self.current_model_name = self.model_names[0]
        self.api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.current_model_name}:generateContent?key={self.api_key}"
        
        logger.info(f"Gemini商品推薦システムを初期化しました (初期モデル: {self.current_model_name})")
    
    def recommend_products(self, query: str, category: str = "general") -> Dict[str, Any]:
        """
        商品を推薦
        
        Args:
            query: 検索クエリ
            category: 商品カテゴリ
            
        Returns:
            商品推薦結果
        """
        # フォールバックモデルを使用して推薦を試行
        for model_name in self.model_names:
            try:
                logger.info(f"モデル {model_name} で商品推薦を試行中...")
                self.current_model_name = model_name
                self.api_url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.current_model_name}:generateContent?key={self.api_key}"
                
                # Gemini Searchを使用して関連情報を収集
                search_results = self._search_with_gemini(query, category)
                
                # 商品推薦の生成
                prompt = self._create_recommendation_prompt(query, category, search_results)
                
                # Gemini APIリクエストの準備
                data = {
                    "contents": [{
                        "parts": [{
                            "text": prompt
                        }]
                    }],
                    "generation_config": {
                        "temperature": 0.7,
                        "maxOutputTokens": 2048,
                        "topK": 40,
                        "topP": 0.95
                    }
                }
                
                # APIリクエストの実行
                response = requests.post(
                    self.api_url,
                    headers={"Content-Type": "application/json"},
                    json=data,
                    timeout=60
                )
                
                if response.status_code == 200:
                    result = response.json()
                    content = result.get("candidates", [{}])[0].get("content", {}).get("parts", [{}])[0].get("text", "")
                    
                    logger.info(f"Gemini商品推薦生成完了 (使用モデル: {model_name})")
                    
                    return {
                        "success": True,
                        "content": content,
                        "search_results": search_results,
                        "query": query,
                        "category": category,
                        "model_used": model_name
                    }
                else:
                    error_msg = f"Gemini API エラー: {response.status_code} - {response.text}"
                    logger.warning(f"モデル {model_name} でエラーが発生: {error_msg}")
                    continue  # 次のモデルを試す
                    
            except Exception as e:
                error_msg = f"Gemini商品推薦エラー (モデル: {model_name}): {e}"
                logger.warning(error_msg)
                continue  # 次のモデルを試す
        
        # すべてのモデルで失敗した場合
        error_msg = "すべてのGeminiモデルで商品推薦に失敗しました"
        logger.error(error_msg)
        return {
            "success": False,
            "content": "",
            "error": error_msg,
            "query": query,
            "category": category,
            "model_used": None
        }
    
    def _search_with_gemini(self, query: str, category: str) -> List[Dict[str, Any]]:
        """
        Gemini Searchを使用して関連情報を検索
        
        Args:
            query: 検索クエリ
            category: 商品カテゴリ
            
        Returns:
            検索結果のリスト
        """
        # 実際のGemini Search APIを使用する場合、ここに実装
        # 現在はモックデータを返す
        mock_results = [
            {
                "title": "最新AIスマートフォン",
                "description": "最先端のAI技術を搭載したスマートフォン。音声認識、画像処理、自然言語処理が可能。",
                "price": "¥89,800",
                "url": "https://example.com/product1",
                "source": "tech_store"
            },
            {
                "title": "AIスピーカー Pro",
                "description": "高音質なAIスピーカー。音楽再生、天気予報、ニュース配信に対応。",
                "price": "¥12,800",
                "url": "https://example.com/product2",
                "source": "audio_store"
            },
            {
                "title": "スマートホームハブ",
                "description": "家電製品を一元管理するAIハブ。照明、エアコン、セキュリティシステムを制御。",
                "price": "¥19,800",
                "url": "https://example.com/product3",
                "source": "home_store"
            }
        ]
        
        logger.info(f"Gemini検索完了: {len(mock_results)}件の結果")
        return mock_results
    
    def _create_recommendation_prompt(self, query: str, category: str, search_results: List[Dict[str, Any]]) -> str:
        """
        商品推薦のためのプロンプトを作成
        
        Args:
            query: 検索クエリ
            category: 商品カテゴリ
            search_results: 検索結果
            
        Returns:
            プロンプト文字列
        """
        # 検索結果を文字列に変換
        search_results_text = ""
        for i, result in enumerate(search_results, 1):
            search_results_text += f"{i}. {result['title']}\n"
            search_results_text += f"   説明: {result['description']}\n"
            search_results_text += f"   価格: {result['price']}\n"
            search_results_text += f"   ソース: {result['source']}\n\n"
        
        prompt = f"""
あなたは商品推薦の専門家です。ユーザーのニーズに合った商品を推薦してください。

ユーザーのリクエスト: {query}
商品カテゴリ: {category}

検索結果:
{search_results_text}

上記の情報を基に、以下の要件に従って商品を推薦してください：

【推薦要件】
1. ユーザーのニーズに最も合った商品を3つ選んでください
2. 各商品について、以下の情報を提供してください：
   - 商品名
   - 価格
   - 主な特徴（箇条書きで3点）
   - 推薦理由（なぜこの商品がユーザーのニーズに合っているのか）
   - 購入リンク

3. 推薦する商品は、検索結果の中から選んでください
4. 商品の推薦順位を明確にしてください（最も推薦する商品を1位とする）
5. 最後に、すべての推薦商品を比較した表を提供してください

【出力形式】
# 商品推薦

## 1位: [商品名]

**価格**: [価格]

**主な特徴**:
- [特徴1]
- [特徴2]
- [特徴3]

**推薦理由**:
[推薦理由]

**購入リンク**: [リンク]

---

## 2位: [商品名]
...

## 比較表
| 順位 | 商品名 | 価格 | 主な特徴 | 推薦ポイント |
|------|--------|------|----------|--------------|
| 1 | ... | ... | ... | ... |

【注意】
- 必ず検索結果に含まれる商品のみを推薦してください
- 商品の情報を正確に伝えてください
- ユーザーのニーズに合った推薦を行ってください
- 説得力のある推薦理由を書いてください
"""
        
        return prompt

# テスト用のコード
if __name__ == "__main__":
    import sys
    
    # ロギング設定
    logging.basicConfig(level=logging.INFO)
    
    def test_product_recommendation():
        """商品推薦のテスト"""
        print("Gemini商品推薦テスト")
        print("=" * 30)
        
        try:
            # 推推薦システムの初期化
            recommender = GeminiProductRecommender()
            
            # テストクエリ
            test_query = "AI機能付きのスマートデバイス"
            test_category = "electronics"
            
            print(f"テストクエリ: {test_query}")
            print(f"カテゴリ: {test_category}")
            
            # 商品推薦の実行
            print("\n商品推薦を実行中...")
            result = recommender.recommend_products(test_query, test_category)
            
            if result["success"]:
                print("✅ 商品推薦成功")
                print(f"使用モデル: {result.get('model_used', 'N/A')}")
                print(f"推薦内容:\n{result['content']}")
            else:
                print(f"❌ 商品推薦失敗: {result.get('error', 'Unknown error')}")
                
        except Exception as e:
            print(f"テスト実行中にエラーが発生しました: {e}")
    
    # テスト実行
    test_product_recommendation()