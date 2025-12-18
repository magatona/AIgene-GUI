#!/usr/bin/env python3
"""
記事コンテンツ検証テスト

このテストは、実際に生成された記事がブログタイプに応じた内容を含むことを検証します。
- AIブログ: 技術的な内容、エンタープライズ活用、研究論文への言及
- ゲーミングブログ: FPS、レイテンシ、ゲーム体験、コストパフォーマンス
"""

import os
import sys
import json
import logging

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.generators.gemini.gemini_article_generator import GeminiArticleGenerator
from src.generators.claude.claude4_article_ge