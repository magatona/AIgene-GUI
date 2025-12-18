#!/usr/bin/env python3
"""
AIgene MCP Server
AIgeneプロジェクト専用のMCPサーバー実装

主な機能:
1. リアルタイムAI情報収集
2. セマンティック画像検索  
3. SEO最適化分析
4. 事実確認・ファクトチェック
"""

import asyncio
import json
import logging
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import aiohttp
import requests
from dataclasses import dataclass
from dotenv import load_dotenv

# MCP関連のインポート（実際の使用時は適切なMCPライブラリを使用）
try:
    from mcp import Server, types
    MCP_AVAILABLE = True
except ImportError:
    # Mock実装
    class Server:
        pass
    
    class types:
        pass
    
    MCP_AVAILABLE = False
    print("⚠️ MCPライブラリが見つかりません。mock実装を使用します。")

load_dotenv()

logger = logging.getLogger(__name__)

@dataclass
class AINewsItem:
    """AI関連ニュース項目"""
    title: str
    url: str
    summary: str
    source: str
    published_date: datetime
    relevance_score: float

@dataclass
class SEOAnalysis:
    """SEO分析結果"""
    score: float
    keywords_density: Dict[str, float]
    readability_score: float
    suggestions: List[str]
    meta_description: str

class AIgeneMCPServer:
    """AIgene専用MCPサーバー"""
    
    def __init__(self):
        """MCPサーバーの初期化"""
        self.server_name = "AIgene MCP Server"
        self.server_version = "1.0.0"
        
        # API設定
        self.gemini_api_key = os.getenv('GEMINI_API_KEY')
        self.google_api_key = os.getenv('GCP_SEARCH_API_KEY')
        self.news_api_key = os.getenv('NEWS_API_KEY', '')  # 新規追加予定
        
        # 既存システムとの統合
        from src.generators.image_search_citation_system import ImageSearchCitationSystem
        self.image_search = ImageSearchCitationSystem()
        
        logger.info(f"{self.server_name} v{self.server_version} 初期化完了")

    async def real_time_ai_news(self, query: str, days_back: int = 7) -> List[AINewsItem]:
        """
        リアルタイムAI情報収集（拡張版）
        
        Args:
            query: 検索キーワード
            days_back: 過去何日分のニュースを取得
            
        Returns:
            AI関連ニュースのリスト
        """
        news_items = []
        
        try:
            # 1. ArXiv論文検索
            arxiv_papers = await self._search_arxiv(query, days_back)
            news_items.extend(arxiv_papers)
            
            # 2. GitHub trending検索
            github_trends = await self._search_github_trends(query)
            news_items.extend(github_trends)
            
            # 3. Google News検索
            google_news = await self._search_google_news(query, days_back)
            news_items.extend(google_news)
            
            # 4. 技術ブログ・公式サイト検索（新規追加）
            tech_blogs = await self._search_tech_blogs(query, days_back)
            news_items.extend(tech_blogs)
            
            # 5. Reddit AI関連検索（新規追加）
            reddit_posts = await self._search_reddit_ai(query, days_back)
            news_items.extend(reddit_posts)
            
            # 6. HackerNews検索（新規追加）
            hn_posts = await self._search_hackernews(query, days_back)
            news_items.extend(hn_posts)
            
            # 7. 関連性とGeminiによる品質評価でソート
            evaluated_items = await self._evaluate_with_gemini(news_items, query)
            
            logger.info(f"リアルタイム情報収集完了: {len(evaluated_items)}件")
            return evaluated_items[:20]  # 上位20件
            
        except Exception as e:
            logger.error(f"リアルタイム情報収集エラー: {e}")
            return []

    async def _search_arxiv(self, query: str, days_back: int) -> List[AINewsItem]:
        """ArXiv論文検索"""
        news_items = []
        
        try:
            # ArXiv API検索
            base_url = "http://export.arxiv.org/api/query"
            search_query = f"all:{query} AND cat:cs.AI OR cat:cs.LG OR cat:cs.CL"
            
            params = {
                'search_query': search_query,
                'start': 0,
                'max_results': 10,
                'sortBy': 'submittedDate',
                'sortOrder': 'descending'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(base_url, params=params) as response:
                    if response.status == 200:
                        content = await response.text()
                        # XMLパースィング（簡略版）
                        papers = self._parse_arxiv_xml(content, days_back)
                        news_items.extend(papers)
            
        except Exception as e:
            logger.error(f"ArXiv検索エラー: {e}")
        
        return news_items

    async def _search_github_trends(self, query: str) -> List[AINewsItem]:
        """GitHub trending検索"""
        news_items = []
        
        try:
            # GitHub API検索（トレンドリポジトリ）
            url = "https://api.github.com/search/repositories"
            params = {
                'q': f"{query} language:python stars:>100 pushed:>2025-01-01",
                'sort': 'stars',
                'order': 'desc',
                'per_page': 5
            }
            
            headers = {
                'Accept': 'application/vnd.github.v3+json',
                'User-Agent': 'AIgene-MCP-Server'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, headers=headers) as response:
                    if response.status == 200:
                        data = await response.json()
                        for repo in data.get('items', []):
                            news_item = AINewsItem(
                                title=f"GitHub: {repo['name']}",
                                url=repo['html_url'],
                                summary=repo.get('description', ''),
                                source='GitHub',
                                published_date=datetime.fromisoformat(repo['created_at'].replace('Z', '+00:00')),
                                relevance_score=min(repo['stargazers_count'] / 1000, 1.0)
                            )
                            news_items.append(news_item)
        
        except Exception as e:
            logger.error(f"GitHub検索エラー: {e}")
        
        return news_items

    async def _search_google_news(self, query: str, days_back: int) -> List[AINewsItem]:
        """Google News検索"""
        news_items = []
        
        try:
            if not self.google_api_key:
                return news_items
                
            # Google Custom Search for News
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.google_api_key,
                'cx': os.getenv('CUSTOM_SEARCH_ENGINE_ID'),
                'q': f"{query} AI site:techcrunch.com OR site:venturebeat.com",
                'num': 5,
                'dateRestrict': f'd{days_back}'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        for item in data.get('items', []):
                            news_item = AINewsItem(
                                title=item.get('title', ''),
                                url=item.get('link', ''),
                                summary=item.get('snippet', ''),
                                source=item.get('displayLink', 'Unknown'),
                                published_date=datetime.now(),
                                relevance_score=0.7
                            )
                            news_items.append(news_item)
        
        except Exception as e:
            logger.error(f"Google News検索エラー: {e}")
        
        return news_items

    async def _search_tech_blogs(self, query: str, days_back: int) -> List[AINewsItem]:
        """技術ブログ・公式サイト検索"""
        news_items = []
        
        try:
            if not self.google_api_key:
                return news_items
            
            # 高品質な技術ブログサイトを対象にした検索
            tech_sites = [
                "openai.com", "anthropic.com", "deepmind.com", "blog.google",
                "engineering.fb.com", "blog.tensorflow.org", "huggingface.co",
                "towardsdatascience.com", "distill.pub", "ai.googleblog.com"
            ]
            
            site_query = " OR ".join([f"site:{site}" for site in tech_sites])
            
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.google_api_key,
                'cx': os.getenv('CUSTOM_SEARCH_ENGINE_ID'),
                'q': f"{query} ({site_query})",
                'num': 10,
                'dateRestrict': f'd{days_back}'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        for item in data.get('items', []):
                            news_item = AINewsItem(
                                title=item.get('title', ''),
                                url=item.get('link', ''),
                                summary=item.get('snippet', ''),
                                source=item.get('displayLink', 'Tech Blog'),
                                published_date=datetime.now(),
                                relevance_score=0.85  # 技術ブログは高品質
                            )
                            news_items.append(news_item)
                            
        except Exception as e:
            logger.error(f"技術ブログ検索エラー: {e}")
        
        return news_items

    async def _search_reddit_ai(self, query: str, days_back: int) -> List[AINewsItem]:
        """Reddit AI関連検索"""
        news_items = []
        
        try:
            if not self.google_api_key:
                return news_items
            
            # Reddit AI関連サブレディット
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.google_api_key,
                'cx': os.getenv('CUSTOM_SEARCH_ENGINE_ID'),
                'q': f"{query} site:reddit.com/r/MachineLearning OR site:reddit.com/r/artificial OR site:reddit.com/r/ArtificialIntelligence",
                'num': 5,
                'dateRestrict': f'd{days_back}'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        for item in data.get('items', []):
                            news_item = AINewsItem(
                                title=f"Reddit: {item.get('title', '')}",
                                url=item.get('link', ''),
                                summary=item.get('snippet', ''),
                                source='Reddit AI Community',
                                published_date=datetime.now(),
                                relevance_score=0.7
                            )
                            news_items.append(news_item)
                            
        except Exception as e:
            logger.error(f"Reddit検索エラー: {e}")
        
        return news_items

    async def _search_hackernews(self, query: str, days_back: int) -> List[AINewsItem]:
        """HackerNews検索"""
        news_items = []
        
        try:
            if not self.google_api_key:
                return news_items
            
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                'key': self.google_api_key,
                'cx': os.getenv('CUSTOM_SEARCH_ENGINE_ID'),
                'q': f"{query} site:news.ycombinator.com",
                'num': 5,
                'dateRestrict': f'd{days_back}'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        for item in data.get('items', []):
                            news_item = AINewsItem(
                                title=f"HN: {item.get('title', '')}",
                                url=item.get('link', ''),
                                summary=item.get('snippet', ''),
                                source='Hacker News',
                                published_date=datetime.now(),
                                relevance_score=0.75
                            )
                            news_items.append(news_item)
                            
        except Exception as e:
            logger.error(f"HackerNews検索エラー: {e}")
        
        return news_items

    async def _evaluate_with_gemini(self, news_items: List[AINewsItem], query: str) -> List[AINewsItem]:
        """Gemini AIによる記事品質評価とランキング"""
        try:
            if not self.gemini_api_key or not news_items:
                return sorted(news_items, key=lambda x: x.relevance_score, reverse=True)
            
            import google.generativeai as genai
            genai.configure(api_key=self.gemini_api_key)
            # 最新モデルを使用
            model = genai.GenerativeModel('gemini-2.5-pro')
            
            evaluated_items = []
            
            for item in news_items:
                try:
                    # Geminiによる品質・関連性評価
                    evaluation_prompt = f"""
以下のAI関連記事を評価してください。

検索クエリ: {query}
タイトル: {item.title}
要約: {item.summary}
ソース: {item.source}

以下の基準で0.0-1.0のスコアを付けてください：
1. 関連性: 検索クエリとの関連度
2. 信頼性: 情報源の信頼度
3. 新鮮度: 情報の新しさ
4. 有用性: 実用的価値

出力形式: {{"relevance": 0.8, "credibility": 0.9, "freshness": 0.7, "utility": 0.8}}"""
                    
                    response = model.generate_content(evaluation_prompt)
                    
                    # レスポンスからスコアを抽出
                    import json
                    import re
                    
                    # JSON部分を抽出
                    json_match = re.search(r'\{[^}]+\}', response.text)
                    if json_match:
                        scores = json.loads(json_match.group())
                        # 総合スコア計算
                        total_score = (scores.get('relevance', 0.5) * 0.4 + 
                                     scores.get('credibility', 0.5) * 0.3 + 
                                     scores.get('freshness', 0.5) * 0.2 + 
                                     scores.get('utility', 0.5) * 0.1)
                        item.relevance_score = total_score
                    
                except Exception as eval_error:
                    logger.warning(f"評価エラー: {eval_error}")
                    # フォールバック: 元のスコアを維持
                
                evaluated_items.append(item)
            
            # スコア順にソート
            evaluated_items.sort(key=lambda x: x.relevance_score, reverse=True)
            
            logger.info(f"✅ Gemini品質評価完了: {len(evaluated_items)}件")
            return evaluated_items
            
        except Exception as e:
            logger.error(f"Gemini評価エラー: {e}")
            return sorted(news_items, key=lambda x: x.relevance_score, reverse=True)

    async def seo_optimize_content(self, content: str, target_keywords: List[str]) -> SEOAnalysis:
        """
        SEO最適化分析
        
        Args:
            content: 記事内容
            target_keywords: ターゲットキーワード
            
        Returns:
            SEO分析結果
        """
        try:
            # 1. キーワード密度分析
            keywords_density = self._analyze_keyword_density(content, target_keywords)
            
            # 2. 読みやすさ分析
            readability_score = self._calculate_readability(content)
            
            # 3. SEO総合スコア計算
            seo_score = self._calculate_seo_score(content, keywords_density, readability_score)
            
            # 4. 改善提案生成
            suggestions = self._generate_seo_suggestions(content, keywords_density, readability_score)
            
            # 5. メタディスクリプション生成
            meta_description = self._generate_meta_description(content, target_keywords)
            
            analysis = SEOAnalysis(
                score=seo_score,
                keywords_density=keywords_density,
                readability_score=readability_score,
                suggestions=suggestions,
                meta_description=meta_description
            )
            
            logger.info(f"SEO分析完了: スコア {seo_score:.2f}")
            return analysis
            
        except Exception as e:
            logger.error(f"SEO分析エラー: {e}")
            return SEOAnalysis(0.0, {}, 0.0, [], "")

    def _analyze_keyword_density(self, content: str, keywords: List[str]) -> Dict[str, float]:
        """キーワード密度分析"""
        word_count = len(content.split())
        density = {}
        
        for keyword in keywords:
            keyword_count = content.lower().count(keyword.lower())
            density[keyword] = (keyword_count / word_count) * 100 if word_count > 0 else 0
        
        return density

    def _calculate_readability(self, content: str) -> float:
        """読みやすさスコア計算（簡易版Flesch-Kincaid）"""
        sentences = content.count('。') + content.count('.') + content.count('!')
        words = len(content.split())
        
        if sentences == 0 or words == 0:
            return 0.0
        
        avg_sentence_length = words / sentences
        
        # 日本語向け簡易読みやすさスコア
        if avg_sentence_length < 15:
            return 0.9
        elif avg_sentence_length < 25:
            return 0.7
        elif avg_sentence_length < 35:
            return 0.5
        else:
            return 0.3

    def _calculate_seo_score(self, content: str, keywords_density: Dict[str, float], readability: float) -> float:
        """SEO総合スコア計算"""
        # 基本スコア
        base_score = 0.3
        
        # 文字数スコア（1000-3000文字が理想）
        word_count = len(content)
        if 1000 <= word_count <= 3000:
            length_score = 0.3
        elif word_count > 3000:
            length_score = 0.2
        else:
            length_score = 0.1
        
        # キーワード密度スコア（1-3%が理想）
        density_score = 0.0
        for density in keywords_density.values():
            if 1.0 <= density <= 3.0:
                density_score += 0.1
            elif density > 0:
                density_score += 0.05
        
        # 読みやすさスコア
        readability_score = readability * 0.3
        
        total_score = base_score + length_score + min(density_score, 0.2) + readability_score
        return min(total_score, 1.0)

    def _generate_seo_suggestions(self, content: str, keywords_density: Dict[str, float], readability: float) -> List[str]:
        """SEO改善提案生成"""
        suggestions = []
        
        # 文字数チェック
        word_count = len(content)
        if word_count < 1000:
            suggestions.append("記事の文字数を1000文字以上に増やすことを推奨します")
        elif word_count > 3000:
            suggestions.append("記事が長すぎます。3000文字以下に調整することを推奨します")
        
        # キーワード密度チェック
        for keyword, density in keywords_density.items():
            if density < 1.0:
                suggestions.append(f"キーワード'{keyword}'の出現頻度を増やしてください（現在: {density:.1f}%）")
            elif density > 3.0:
                suggestions.append(f"キーワード'{keyword}'の出現頻度が高すぎます（現在: {density:.1f}%）")
        
        # 読みやすさチェック
        if readability < 0.5:
            suggestions.append("文章をより短く、読みやすくすることを推奨します")
        
        # 見出し構造チェック
        if content.count('#') < 3:
            suggestions.append("見出し（H2、H3）を追加して記事構造を改善してください")
        
        return suggestions

    def _generate_meta_description(self, content: str, keywords: List[str]) -> str:
        """メタディスクリプション生成"""
        # 記事の最初の段落から抽出
        paragraphs = content.split('\n\n')
        first_paragraph = paragraphs[0] if paragraphs else content[:200]
        
        # 不要な文字を除去
        clean_text = first_paragraph.replace('#', '').replace('*', '').strip()
        
        # 160文字以内に調整
        if len(clean_text) > 160:
            clean_text = clean_text[:157] + "..."
        
        return clean_text

    async def fact_check_article(self, content: str) -> Dict[str, Any]:
        """
        記事の事実確認（基本版）
        
        Args:
            content: 記事内容
            
        Returns:
            事実確認結果
        """
        try:
            # 基本的な事実確認項目
            checks = {
                'has_sources': bool(content.count('http') > 0),
                'has_dates': bool(any(year in content for year in ['2023', '2024', '2025'])),
                'has_statistics': bool(any(char in content for char in ['%', '億', '万'])),
                'credibility_score': 0.7  # 基本スコア
            }
            
            # 信頼性スコア計算
            score = 0.5
            if checks['has_sources']:
                score += 0.2
            if checks['has_dates']:
                score += 0.2
            if checks['has_statistics']:
                score += 0.1
            
            checks['credibility_score'] = min(score, 1.0)
            
            logger.info(f"事実確認完了: 信頼性スコア {checks['credibility_score']:.2f}")
            return checks
            
        except Exception as e:
            logger.error(f"事実確認エラー: {e}")
            return {'credibility_score': 0.5}

    def _parse_arxiv_xml(self, xml_content: str, days_back: int) -> List[AINewsItem]:
        """ArXiv XMLレスポンスをパース（簡略版）"""
        news_items = []
        
        # 実際の実装では適切なXMLパーサーを使用
        # ここでは簡略版として基本的な文字列操作を使用
        
        try:
            import re
            
            # タイトル抽出
            titles = re.findall(r'<title>(.*?)</title>', xml_content)
            links = re.findall(r'<id>(.*?)</id>', xml_content)
            summaries = re.findall(r'<summary>(.*?)</summary>', xml_content, re.DOTALL)
            
            for i, (title, link, summary) in enumerate(zip(titles[1:], links[1:], summaries)):
                # 最初の要素はフィード情報なのでスキップ
                if i >= 10:  # 最大10件
                    break
                    
                news_item = AINewsItem(
                    title=title.strip(),
                    url=link.strip(),
                    summary=summary.strip()[:200] + "...",
                    source='ArXiv',
                    published_date=datetime.now(),
                    relevance_score=0.8
                )
                news_items.append(news_item)
        
        except Exception as e:
            logger.error(f"ArXiv XML解析エラー: {e}")
        
        return news_items

# MCPサーバーのモック実装（MCPライブラリがない場合）
class MockMCPServer:
    """MCPが利用できない場合のモック実装"""
    
    def __init__(self):
        self.aigene_server = AIgeneMCPServer()
        print("🔧 Mock MCP Server initialized")
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """MCPツール呼び出しのモック"""
        
        if tool_name == "real_time_ai_news":
            news_items = await self.aigene_server.real_time_ai_news(
                arguments.get("query", ""),
                arguments.get("days_back", 7)
            )
            return {
                "success": True,
                "data": [
                    {
                        "title": item.title,
                        "url": item.url,
                        "summary": item.summary,
                        "source": item.source,
                        "relevance_score": item.relevance_score
                    }
                    for item in news_items
                ]
            }
        
        elif tool_name == "seo_optimize_content":
            analysis = await self.aigene_server.seo_optimize_content(
                arguments.get("content", ""),
                arguments.get("target_keywords", [])
            )
            return {
                "success": True,
                "data": {
                    "score": analysis.score,
                    "keywords_density": analysis.keywords_density,
                    "readability_score": analysis.readability_score,
                    "suggestions": analysis.suggestions,
                    "meta_description": analysis.meta_description
                }
            }
        
        elif tool_name == "fact_check_article":
            result = await self.aigene_server.fact_check_article(
                arguments.get("content", "")
            )
            return {
                "success": True,
                "data": result
            }
        
        else:
            return {"success": False, "error": f"Unknown tool: {tool_name}"}

# 使用例とテスト関数
async def test_mcp_tools():
    """MCPツールのテスト"""
    print("🧪 AIgene MCP Tools テスト開始")
    
    # モックサーバーを使用
    mcp_server = MockMCPServer()
    
    # 1. リアルタイム情報収集テスト
    print("\n📰 リアルタイムAI情報収集テスト")
    news_result = await mcp_server.call_tool(
        "real_time_ai_news",
        {"query": "Claude AI", "days_back": 7}
    )
    
    if news_result["success"]:
        print(f"✅ ニュース収集成功: {len(news_result['data'])}件")
        for item in news_result["data"][:3]:
            print(f"  - {item['title'][:50]}... ({item['source']})")
    
    # 2. SEO最適化テスト
    print("\n🔍 SEO最適化分析テスト")
    test_content = """
    # Claude AIの最新ベンチマーク結果
    
    Claude AIは2025年最新のベンチマークテストで優秀な結果を示しました。
    特に自然言語処理タスクでは90%以上の精度を記録しています。
    
    ## 主な特徴
    Claude AIの主な特徴は以下の通りです：
    - 高い安全性
    - 優れた推論能力
    - 多言語対応
    """
    
    seo_result = await mcp_server.call_tool(
        "seo_optimize_content",
        {
            "content": test_content,
            "target_keywords": ["Claude AI", "ベンチマーク", "性能"]
        }
    )
    
    if seo_result["success"]:
        data = seo_result["data"]
        print(f"✅ SEO分析完了:")
        print(f"  - SEOスコア: {data['score']:.2f}")
        print(f"  - 読みやすさ: {data['readability_score']:.2f}")
        print(f"  - 改善提案数: {len(data['suggestions'])}")
    
    # 3. 事実確認テスト
    print("\n✅ 事実確認テスト")
    fact_result = await mcp_server.call_tool(
        "fact_check_article",
        {"content": test_content}
    )
    
    if fact_result["success"]:
        data = fact_result["data"]
        print(f"✅ 事実確認完了:")
        print(f"  - 信頼性スコア: {data['credibility_score']:.2f}")
        print(f"  - ソース有無: {data['has_sources']}")
        print(f"  - 日付情報: {data['has_dates']}")

if __name__ == "__main__":
    asyncio.run(test_mcp_tools())