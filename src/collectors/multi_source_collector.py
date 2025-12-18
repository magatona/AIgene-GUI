#!/usr/bin/env python3
"""Multi-source intelligence collector for AIgene.

Provides focused research pipelines for different blog types (AI or gaming)
by aggregating high-signal items from Reddit, Hacker News, GitHub, and RSS feeds.
"""

import os
import logging
import requests
import feedparser
from copy import deepcopy
from typing import Dict, List, Any, Optional, Union
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

# Only consider articles newer than this threshold
def _parse_threshold_date() -> datetime:
    year, month, day = 2025, 4, 1
    return datetime(year, month, day)

MIN_DATE_THRESHOLD = _parse_threshold_date()

FOCUS_CONFIGS: Dict[str, Dict[str, Any]] = {
    "ai": {
        "rss_feeds": [
            "https://openai.com/blog/rss.xml",
            "https://blog.google/technology/ai/rss/",
            "https://www.anthropic.com/news/rss",
            "https://feeds.feedburner.com/oreilly/radar",
            "https://machinelearningmastery.com/feed/",
            "https://distill.pub/rss.xml",
            "https://techcrunch.com/category/artificial-intelligence/feed/",
            "https://www.theverge.com/ai-artificial-intelligence/rss/index.xml",
            "https://venturebeat.com/ai/feed/",
            "https://www.wired.com/feed/category/business/artificial-intelligence/latest/rss"
        ],
        "reddit_subreddits": [
            "MachineLearning",
            "artificial",
            "ChatGPT",
            "OpenAI",
            "singularity",
            "ArtificialIntelligence",
            "technology",
            "Futurology",
            "programming",
            "dataisbeautiful"
        ],
        "keyword_groups": {
            "chatgpt": ["chatgpt"],
            "gpt": ["gpt", "gpt-4", "gpt4", "gpt-5", "gpt5"],
            "gemini": ["gemini"],
            "claude": ["claude"],
            "openai": ["openai"],
            "llm": ["llm", "large language model"],
            "ai": ["ai", "artificial intelligence"],
            "machine_learning": ["machine learning", "ml"],
            "robotics": ["robotics", "robot"]
        },
        "keyword_labels": {
            "chatgpt": "ChatGPT",
            "gpt": "GPT models",
            "gemini": "Gemini",
            "claude": "Claude",
            "openai": "OpenAI",
            "llm": "Large language models",
            "ai": "AI",
            "machine_learning": "Machine learning",
            "robotics": "Robotics"
        },
        "topic_templates": {
            "chatgpt": "Practical strategies for the latest ChatGPT capabilities",
            "gpt": "New GPT-model releases and enterprise adoption insights",
            "gemini": "How Google Gemini is reshaping AI tooling in 2025",
            "claude": "Claude breakthroughs and safe AI deployment practices",
            "openai": "OpenAI ecosystem updates and policy shifts to watch",
            "llm": "LLM optimisation trends and responsible usage guidelines",
            "ai": "High-impact AI case studies from 2025",
            "machine_learning": "Frontier machine learning research and applications",
            "robotics": "Robotics innovations powered by advanced AI",
            "github": "Emerging open-source AI projects to watch",
            "reddit": "Community-driven AI discussions worth covering",
            "hackernews": "Expert takes on AI from industry leaders",
            "rss": "Week-in-review of AI news from top publications",
            "default": "Key AI trends and developments with actionable insights"
        },
        "context_labels": {
            "keywords": "Trending AI keywords",
            "reddit": "Reddit highlights",
            "hackernews": "Hacker News discussions",
            "github": "GitHub projects",
            "rss": "Press coverage",
            "fallback_context": "Focus on authoritative AI developments published in 2025 or later."
        },
        "thresholds": {
            "reddit": 40,
            "hackernews": 40,
            "github": 80
        },
        "github_query": "machine learning OR artificial intelligence OR ChatGPT OR LLM OR Gemini OR Claude"
    },
    "gaming": {
        "rss_feeds": [
            "https://feeds.ign.com/ign/all",
            "https://www.gamespot.com/feeds/mashup/",
            "https://www.pcgamer.com/rss/",
            "https://www.polygon.com/rss/index.xml",
            "https://kotaku.com/rss",
            "https://www.gamesindustry.biz/feed",
            "https://www.nintendolife.com/feeds/latest",
            "https://press-start.com.au/feed/",
            "https://www.gameinformer.com/rss.xml",
            "https://blog.playstation.com/feed/"
        ],
        "reddit_subreddits": [
            "gaming",
            "Games",
            "pcgaming",
            "PS5",
            "xboxseriesx",
            "NintendoSwitch",
            "Steam",
            "GamesIndustry",
            "IndieDev",
            "GameDeals"
        ],
        "keyword_groups": {
            "ps5": ["ps5", "playstation", "sony"],
            "xbox": ["xbox", "series x", "series s", "microsoft gaming"],
            "switch": ["switch", "nintendo"],
            "steam": ["steam", "valve"],
            "pcgaming": ["pc gaming", "pc gamer", "pc hardware"],
            "release": ["release", "launch", "trailer", "announcement", "coming soon", "dlc", "update"],
            "esports": ["esports", "tournament", "competitive"],
            "indie": ["indie", "indie game"],
            "vr": ["vr", "virtual reality", "mixed reality", "xr"],
            "mobile": ["mobile gaming", "android game", "ios game"]
        },
        "keyword_labels": {
            "ps5": "PlayStation ecosystem",
            "xbox": "Xbox and Microsoft Gaming",
            "switch": "Nintendo Switch",
            "steam": "Steam platform",
            "pcgaming": "PC gaming hardware",
            "release": "Major releases and updates",
            "esports": "Esports scene",
            "indie": "Indie highlights",
            "vr": "VR/AR gaming",
            "mobile": "Mobile gaming"
        },
        "topic_templates": {
            "ps5": "PlayStation 5 releases and ecosystem strategy",
            "xbox": "Xbox Series updates and Microsoft studio roadmaps",
            "switch": "Nintendo Switch exclusives and hardware rumours",
            "steam": "Steam platform updates and PC storefront trends",
            "pcgaming": "High-end PC gaming builds and performance tips",
            "release": "Major 2025 game launches, DLC, and live-service updates",
            "esports": "Esports tournaments and competitive scene insights",
            "indie": "Breakout indie games and developer spotlights",
            "vr": "VR and AR gaming experiences worth following",
            "mobile": "Mobile gaming hits and monetisation trends",
            "github": "Open-source tools and engines for game creators",
            "reddit": "Community-fuelled gaming discussions to monitor",
            "hackernews": "Tech and business angles shaping the games industry",
            "rss": "Weekly digest of gaming press coverage",
            "default": "Essential 2025 gaming stories for mainstream audiences"
        },
        "context_labels": {
            "keywords": "Gaming keyword momentum",
            "reddit": "Reddit community chatter",
            "hackernews": "Industry and tech discussions",
            "github": "Game dev projects",
            "rss": "Press coverage",
            "fallback_context": "Highlight impactful gaming news and releases from 2025 onward."
        },
        "thresholds": {
            "reddit": 60,
            "hackernews": 30,
            "github": 40
        },
        "github_query": "game development OR unreal engine OR unity engine OR godot game OR game tools"
    },
    "premium": {
        "rss_feeds": [
            "https://openai.com/blog/rss.xml",
            "https://blog.google/technology/ai/rss/",
            "https://www.anthropic.com/news/rss",
            "https://feeds.feedburner.com/oreilly/radar",
            "https://machinelearningmastery.com/feed/",
            "https://techcrunch.com/category/artificial-intelligence/feed/",
            "https://www.theverge.com/ai-artificial-intelligence/rss/index.xml",
            "https://venturebeat.com/ai/feed/"
        ],
        "reddit_subreddits": [
            "MachineLearning",
            "artificial",
            "ChatGPT",
            "OpenAI",
            "singularity",
            "ArtificialIntelligence",
            "technology",
            "Futurology",
            "entrepreneur",
            "business"
        ],
        "keyword_groups": {
            "monetization": ["monetization", "revenue", "business model", "pricing"],
            "content_creation": ["content creation", "blogging", "writing", "publishing"],
            "ai_tools": ["ai tools", "productivity", "automation", "workflow"],
            "online_business": ["online business", "digital marketing", "affiliate"],
            "premium_content": ["premium content", "paid content", "subscription"],
            "note": ["note", "note.com", "note platform"],
            "coconala": ["coconala", "skill sharing", "freelance"],
            "brain": ["brain", "knowledge sharing", "tips"]
        },
        "keyword_labels": {
            "monetization": "Monetization strategies",
            "content_creation": "Content creation",
            "ai_tools": "AI productivity tools",
            "online_business": "Online business",
            "premium_content": "Premium content",
            "note": "note platform",
            "coconala": "Coconala marketplace",
            "brain": "Brain platform"
        },
        "topic_templates": {
            "monetization": "Effective monetization strategies for digital content creators",
            "content_creation": "Advanced content creation techniques for premium value",
            "ai_tools": "AI-powered tools for content creators and entrepreneurs",
            "online_business": "Building sustainable online business models",
            "premium_content": "Creating high-value premium content that sells",
            "note": "Maximizing revenue on note platform",
            "coconala": "Success strategies for Coconala service providers",
            "brain": "Knowledge monetization on Brain platform",
            "github": "Open-source tools for content creators",
            "reddit": "Community insights on content monetization",
            "hackernews": "Tech entrepreneur perspectives on content business",
            "rss": "Latest trends in digital content monetization",
            "default": "Premium content creation and monetization insights"
        },
        "context_labels": {
            "keywords": "Content monetization trends",
            "reddit": "Creator community discussions",
            "hackernews": "Business and tech insights",
            "github": "Creator tools and platforms",
            "rss": "Industry coverage",
            "fallback_context": "Focus on actionable strategies for premium content creation and monetization."
        },
        "thresholds": {
            "reddit": 30,
            "hackernews": 25,
            "github": 50
        },
        "github_query": "content management OR blogging platform OR creator tools OR monetization"
    }
}


class MultiSourceCollector:
    """Collects high quality research signals for the requested focus."""

    def __init__(self, focus: str = "ai"):
        self.focus = focus if focus in FOCUS_CONFIGS else "ai"
        config = deepcopy(FOCUS_CONFIGS[self.focus])

        self.reddit_client_id = os.getenv("REDDIT_CLIENT_ID")
        self.reddit_client_secret = os.getenv("REDDIT_CLIENT_SECRET")
        self.reddit_user_agent = "AIgene:v1.0 (by /u/your_username)"

        self.rss_feeds: List[str] = config["rss_feeds"]
        self.reddit_subreddits: List[str] = config["reddit_subreddits"]
        self.keyword_groups: Dict[str, List[str]] = config["keyword_groups"]
        self.keyword_labels: Dict[str, str] = config["keyword_labels"]
        self.topic_templates: Dict[str, str] = config["topic_templates"]
        self.context_labels: Dict[str, str] = config["context_labels"]
        self.thresholds: Dict[str, int] = config["thresholds"]
        self.github_query: str = config["github_query"]

        self.keyword_synonyms = [syn.lower() for synonyms in self.keyword_groups.values() for syn in synonyms]

    def collect_all_sources(self, max_items_per_source: int = 10) -> Dict[str, Union[List[Dict[str, Any]], Dict[str, Any]]]:
        """Aggregate research signals from all configured sources."""
        results: Dict[str, Union[List[Dict[str, Any]], Dict[str, Any]]] = {
            "reddit": [],
            "hackernews": [],
            "github": [],
            "rss": [],
            "summary": {}
        }

        try:
            logger.info("Collecting Reddit trends...")
            reddit_raw = self.collect_reddit_trends(max_items_per_source)
            results["reddit"] = self._select_top_items(
                reddit_raw,
                sort_key="score",
                min_value=self.thresholds.get("reddit", 0),
                limit=max_items_per_source
            )

            logger.info("Collecting Hacker News trends...")
            hn_raw = self.collect_hackernews_trends(max_items_per_source)
            results["hackernews"] = self._select_top_items(
                hn_raw,
                sort_key="score",
                min_value=self.thresholds.get("hackernews", 0),
                limit=max_items_per_source
            )

            logger.info("Collecting GitHub trends...")
            github_raw = self.collect_github_trends(max_items_per_source)
            results["github"] = self._select_top_items(
                github_raw,
                sort_key="score",
                min_value=self.thresholds.get("github", 0),
                limit=max_items_per_source
            )

            logger.info("Collecting RSS coverage...")
            results["rss"] = self.collect_rss_trends(max_items_per_source)

            results["summary"] = self.generate_summary(results)  # type: ignore

            logger.info(
                "Signals gathered (>= %s): Reddit(%d) HN(%d) GitHub(%d) RSS(%d)",
                MIN_DATE_THRESHOLD.date(),
                len(results["reddit"]),  # type: ignore
                len(results["hackernews"]),  # type: ignore
                len(results["github"]),  # type: ignore
                len(results["rss"])  # type: ignore
            )
        except Exception as exc:
            logger.error("Research aggregation failed: %s", exc, exc_info=True)

        return results

    def collect_reddit_trends(self, max_items: int = 10) -> List[Dict[str, Any]]:
        """Fetch high-engagement Reddit posts for configured subreddits."""
        trends: List[Dict[str, Any]] = []
        per_subreddit = max(1, max_items // max(1, len(self.reddit_subreddits)))

        try:
            limit = min(max(6, len(self.reddit_subreddits)), len(self.reddit_subreddits))
            for subreddit in self.reddit_subreddits[:limit]:
                url = f"https://www.reddit.com/r/{subreddit}/hot.json"
                headers = {"User-Agent": self.reddit_user_agent}

                response = requests.get(url, headers=headers, timeout=10)
                response.raise_for_status()
                data = response.json()

                posts = data.get("data", {}).get("children", [])
                for post in posts[:per_subreddit]:
                    post_data = post.get("data", {})
                    created_ts = post_data.get("created_utc")
                    if not created_ts:
                        continue

                    created_time = datetime.fromtimestamp(created_ts)
                    if created_time < MIN_DATE_THRESHOLD:
                        continue

                    trend_info = {
                        "title": post_data.get("title", "")[:160],
                        "content": post_data.get("selftext", "")[:240],
                        "score": post_data.get("score", 0),
                        "comments": post_data.get("num_comments", 0),
                        "url": f"https://reddit.com{post_data.get('permalink', '')}",
                        "subreddit": subreddit,
                        "created": created_time.isoformat(),
                        "source": "reddit"
                    }
                    trends.append(trend_info)
        except Exception as exc:
            logger.error("Reddit collection failed: %s", exc)

        return trends

    def collect_hackernews_trends(self, max_items: int = 10) -> List[Dict[str, Any]]:
        """Fetch Hacker News stories that align with focus keywords."""
        trends: List[Dict[str, Any]] = []

        try:
            top_stories_url = "https://hacker-news.firebaseio.com/v0/topstories.json"
            response = requests.get(top_stories_url, timeout=10)
            response.raise_for_status()
            story_ids = response.json()[:50]

            for story_id in story_ids:
                if len(trends) >= max_items:
                    break

                story_url = f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json"
                story_response = requests.get(story_url, timeout=5)
                story_response.raise_for_status()
                story = story_response.json()

                if not story or "title" not in story:
                    continue

                story_time = datetime.fromtimestamp(story.get("time", 0))
                if story_time < MIN_DATE_THRESHOLD:
                    continue

                title = story["title"]
                title_lower = title.lower()
                if not any(keyword in title_lower for keyword in self.keyword_synonyms):
                    continue

                trend_info = {
                    "title": title[:160],
                    "content": story.get("text", "")[:240],
                    "score": story.get("score", 0),
                    "comments": story.get("descendants", 0),
                    "url": story.get("url", f"https://news.ycombinator.com/item?id={story_id}"),
                    "created": story_time.isoformat(),
                    "source": "hackernews"
                }
                trends.append(trend_info)
        except Exception as exc:
            logger.error("Hacker News collection failed: %s", exc)

        return trends

    def collect_github_trends(self, max_items: int = 10) -> List[Dict[str, Any]]:
        """Use GitHub search API to surface relevant repositories."""
        trends: List[Dict[str, Any]] = []
        seen_repos = set()  # 重複を避けるためのセット

        try:
            # 複数の戦略で情報を収集
            strategies = [
                {"sort": "updated", "order": "desc"},
                {"sort": "stars", "order": "desc"},
            ]
            
            items_per_strategy = max(5, max_items // len(strategies))
            
            for strategy in strategies:
                if len(trends) >= max_items:
                    break
                    
                query = self.github_query
                url = "https://api.github.com/search/repositories"
                params = {
                    "q": f"{query} created:>2025-04-01",
                    "sort": strategy["sort"],
                    "order": strategy["order"],
                    "per_page": items_per_strategy
                }

                try:
                    response = requests.get(url, params=params, timeout=15)
                    response.raise_for_status()
                    data = response.json()

                    for repo in data.get("items", []):
                        # 重複チェック
                        repo_id = repo.get("full_name", "")
                        if repo_id in seen_repos:
                            continue
                        seen_repos.add(repo_id)
                        
                        trend_info = {
                            "title": repo.get("full_name", ""),
                            "content": (repo.get("description") or "")[:240],
                            "score": repo.get("stargazers_count", 0),
                            "language": repo.get("language", "Unknown"),
                            "url": repo.get("html_url", ""),
                            "created": repo.get("created_at", ""),
                            "updated": repo.get("updated_at", ""),
                            "source": "github"
                        }
                        trends.append(trend_info)
                        
                        if len(trends) >= max_items:
                            break
                except requests.exceptions.RequestException as e:
                    logger.warning("GitHub API request failed: %s", e)
                    continue
                except Exception as e:
                    logger.warning("GitHub collection strategy failed: %s", e)
                    continue
                    
            # スコアでソートして上位を返す
            trends.sort(key=lambda x: x.get("score", 0), reverse=True)
            
        except Exception as exc:
            logger.error("GitHub collection failed: %s", exc)

        return trends[:max_items]

    def collect_rss_trends(self, max_items: int = 10) -> List[Dict[str, Any]]:
        """Parse configured RSS feeds and keep only recent posts."""
        trends: List[Dict[str, Any]] = []
        per_feed = max(1, max_items // max(1, len(self.rss_feeds)))

        try:
            for feed_url in self.rss_feeds:
                try:
                    feed = feedparser.parse(feed_url)
                    entries = getattr(feed, 'entries', []) or []

                    for entry in entries[:per_feed]:
                        if entry is None:
                            continue
                            
                        published_time = self._extract_published_time(entry)
                        if published_time and published_time < MIN_DATE_THRESHOLD:
                            continue

                        trend_info = {
                            "title": (getattr(entry, 'title', "") or "")[:160],
                            "content": (getattr(entry, 'summary', "") or "")[:240],
                            "url": getattr(entry, 'link', "") or "",
                            "published": published_time.isoformat() if published_time else "",
                            "source": "rss",
                            "feed_title": getattr(getattr(feed, 'feed', {}), 'title', "Unknown Feed") if hasattr(feed, 'feed') else "Unknown Feed"
                        }
                        trends.append(trend_info)
                except Exception as feed_exc:
                    logger.warning("RSS collection issue (%s): %s", feed_url, feed_exc)
                    continue
        except Exception as exc:
            logger.error("RSS aggregation failed: %s", exc)

        return trends

    def generate_summary(self, results: Dict[str, Union[List[Dict[str, Any]], Dict[str, Any]]]) -> Dict[str, Any]:
        """Build a high-level summary of collected signals."""
        try:
            # 型を適切にキャスト
            reddit_results = results.get("reddit", []) or []
            hn_results = results.get("hackernews", []) or []
            github_results = results.get("github", []) or []
            rss_results = results.get("rss", []) or []
            
            total_items = len(reddit_results) + len(hn_results) + len(github_results) + len(rss_results)

            titles: List[str] = []
            for source_results in [reddit_results, hn_results, github_results, rss_results]:
                for item in source_results:
                    if isinstance(item, dict):
                        titles.append((item.get("title", "") or "").lower())

            keyword_counts = self._count_focus_keywords(titles)
            top_keywords = sorted(keyword_counts.items(), key=lambda item: item[1], reverse=True)

            summary = {
                "focus": self.focus,
                "total_items": total_items,
                "sources_count": {
                    "reddit": len(reddit_results),
                    "hackernews": len(hn_results),
                    "github": len(github_results),
                    "rss": len(rss_results)
                },
                "top_keywords": top_keywords,
                "insights": self._build_summary_insights(top_keywords, results)  # type: ignore
            }

            return summary
        except Exception as exc:
            logger.error("Summary generation failed: %s", exc)
            return {"focus": self.focus, "total_items": 0, "sources_count": {}, "top_keywords": [], "insights": []}

    def generate_article_topics(self, results: Dict[str, Union[List[Dict[str, Any]], Dict[str, Any]]]) -> List[str]:
        """Convert research signals into concrete article topic suggestions."""
        topics: List[str] = []
        summary_dict = results.get("summary", {})
        # summary_dictが辞書であることを確認
        if isinstance(summary_dict, dict):
            top_keywords = summary_dict.get("top_keywords", [])
        else:
            top_keywords = []

        for keyword, _count in top_keywords[:3]:
            template = self.topic_templates.get(keyword)
            if template:
                topics.append(template)

        # 型を適切にキャスト
        github_results = results.get("github", []) or []
        reddit_results = results.get("reddit", []) or []
        hn_results = results.get("hackernews", []) or []
        rss_results = results.get("rss", []) or []

        if github_results:
            template = self.topic_templates.get("github")
            if template:
                topics.append(template)

        if reddit_results:
            template = self.topic_templates.get("reddit")
            if template:
                topics.append(template)

        if hn_results:
            template = self.topic_templates.get("hackernews")
            if template:
                topics.append(template)

        if rss_results:
            template = self.topic_templates.get("rss")
            if template:
                topics.append(template)

        if not topics:
            topics.append(self.topic_templates.get("default", "Latest stories and insights"))

        unique_topics: List[str] = []
        seen = set()
        for topic in topics:
            if topic not in seen:
                unique_topics.append(topic)
                seen.add(topic)

        return unique_topics[:5]

    def _build_summary_insights(self, top_keywords: List[Any], results: Dict[str, Union[List[Dict[str, Any]], Dict[str, Any]]]) -> List[str]:
        insights: List[str] = []

        if top_keywords:
            formatted = ", ".join(
                f"{self._format_keyword(keyword)}({count})" for keyword, count in top_keywords[:5]
            )
            insights.append(f"Keyword momentum: {formatted}")

        # 型を適切にキャスト
        reddit_results = results.get("reddit", []) or []
        github_results = results.get("github", []) or []
        hn_results = results.get("hackernews", []) or []
        rss_results = results.get("rss", []) or []

        if reddit_results:
            insights.append(f"Reddit sources: {len(reddit_results)}")
        if github_results:
            insights.append(f"GitHub repos: {len(github_results)}")

        return insights

    def _select_top_items(self, items: List[Dict[str, Any]], sort_key: str, min_value: int, limit: int) -> List[Dict[str, Any]]:
        if not items:
            return []

        deduped = self._deduplicate_items(items)
        filtered = [item for item in deduped if item.get(sort_key, 0) >= min_value]
        if not filtered:
            filtered = deduped

        filtered.sort(key=lambda item: item.get(sort_key, 0), reverse=True)
        return filtered[:limit] if limit else filtered

    def _deduplicate_items(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        seen = set()
        deduped: List[Dict[str, Any]] = []
        for item in items:
            title = item.get("title", "").strip().lower()
            url = item.get("url", "").strip().lower()
            key = (title, url)
            if key in seen:
                continue
            seen.add(key)
            deduped.append(item)
        return deduped

    def _count_focus_keywords(self, titles: List[str]) -> Dict[str, int]:
        counts: Dict[str, int] = {}
        for canonical, synonyms in self.keyword_groups.items():
            synonyms_lower = [s.lower() for s in synonyms]
            for title in titles:
                if any(syn in title for syn in synonyms_lower):
                    counts[canonical] = counts.get(canonical, 0) + 1
        return counts

    def _build_context_from_results(self, results: Dict[str, Any]) -> str:
        try:
            context_parts: List[str] = []
            summary = results.get("summary", {})
            top_keywords = summary.get("top_keywords", [])
            if top_keywords:
                keyword_text = ", ".join(self._format_keyword(keyword) for keyword, _ in top_keywords[:5])
                context_parts.append(f"{self.context_labels['keywords']}: {keyword_text}")

            reddit_items = results.get("reddit", [])[:3]
            if reddit_items:
                reddit_topics = [item.get("title", "") for item in reddit_items]
                context_parts.append(f"{self.context_labels['reddit']}: {'; '.join(reddit_topics)}")

            hn_items = results.get("hackernews", [])[:3]
            if hn_items:
                hn_topics = [item.get("title", "") for item in hn_items]
                context_parts.append(f"{self.context_labels['hackernews']}: {'; '.join(hn_topics)}")

            github_items = results.get("github", [])[:3]
            if github_items:
                github_topics = [item.get("title", "") for item in github_items]
                context_parts.append(f"{self.context_labels['github']}: {'; '.join(github_topics)}")

            rss_items = results.get("rss", [])[:3]
            if rss_items:
                rss_topics = [item.get("title", "") for item in rss_items]
                context_parts.append(f"{self.context_labels['rss']}: {'; '.join(rss_topics)}")

            return "\n".join(context_parts) if context_parts else self.context_labels["fallback_context"]
        except Exception as exc:
            logger.error("Context build failed: %s", exc)
            return self.context_labels["fallback_context"]

    def _format_keyword(self, keyword: str) -> str:
        return self.keyword_labels.get(keyword, keyword.replace("_", " ").title())

    def _extract_published_time(self, entry: Any) -> Optional[datetime]:
        try:
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                return datetime(*entry.published_parsed[:6])
            if "published" in entry:
                try:
                    from dateutil import parser as date_parser  # type: ignore

                    return date_parser.parse(entry.published)
                except Exception:
                    return None
        except Exception:
            return None
        return None

    def build_context(self, results: Dict[str, Any]) -> str:
        """Public helper so flows can reuse formatted context."""
        return self._build_context_from_results(results)


def build_context_from_results(collector: MultiSourceCollector, results: Dict[str, Any]) -> str:
    """Legacy helper retained for backward compatibility."""
    return collector.build_context(results)
