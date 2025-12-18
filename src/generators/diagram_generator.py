#!/usr/bin/env python3
"""
記事後処理用図解生成器

生成された記事を分析して、適切な位置にMermaid図解を挿入する
"""

import os
import logging
import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

@dataclass
class DiagramSuggestion:
    """図解提案クラス"""
    diagram_type: str  # flowchart, mindmap, sequence, etc.
    title: str
    mermaid_code: str
    insert_position: int  # 記事内の挿入位置（行番号）
    description: str

class DiagramGenerator:
    """記事後処理用図解生成器"""
    
    def __init__(self):
        """初期化"""
        self.api_key = os.getenv("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("GEMINI_API_KEY環境変数が設定されていません")
        
        genai.configure(api_key=self.api_key)
        
        # 最新モデルのフォールバックリスト
        self.models = [
            "gemini-2.5-pro",
            "gemini-2.0-flash-exp",
            "gemini-1.5-pro-latest",
            "gemini-pro"
        ]
        
        logger.info("図解生成器を初期化しました")
    
    def generate_diagrams_for_article(self, article_title: str, article_content: str, max_diagrams: int = 2) -> List[DiagramSuggestion]:
        """
        記事に適した図解を生成する
        
        Args:
            article_title: 記事のタイトル
            article_content: 記事の内容（Markdown形式）
            max_diagrams: 最大図解数
            
        Returns:
            図解提案のリスト
        """
        # 記事が図解に適しているかチェック
        if not self._should_add_diagrams(article_title, article_content):
            logger.info("この記事には図解が不要と判定されました")
            return []
        
        prompt = self._build_diagram_prompt(article_title, article_content, max_diagrams)
        
        for model_name in self.models:
            try:
                logger.info(f"🎨 {model_name}で図解を生成中...")
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(prompt)
                
                if response and hasattr(response, 'text') and response.text:
                    diagrams = self._parse_diagram_response(response.text, article_content)
                    if diagrams:
                        logger.info(f"✅ {len(diagrams)}個の図解を生成しました")
                        return diagrams
                    else:
                        logger.warning(f"⚠️ {model_name}で図解の解析に失敗")
                        continue
                else:
                    logger.warning(f"⚠️ {model_name}からの応答が空でした")
                    continue
                    
            except Exception as e:
                logger.warning(f"❌ {model_name}で図解生成失敗: {e}")
                continue
        
        logger.warning("全てのモデルで図解生成に失敗しました")
        return []
    
    def _should_add_diagrams(self, title: str, content: str) -> bool:
        """記事に図解を追加すべきかを判定"""
        # 技術的な内容、プロセス、比較などがある場合は図解が有効
        diagram_keywords = [
            "手順", "ステップ", "プロセス", "フロー", "流れ",
            "比較", "違い", "関係", "構造", "アーキテクチャ",
            "仕組み", "メカニズム", "システム", "モデル",
            "分類", "種類", "タイプ", "カテゴリ"
        ]
        
        text = (title + " " + content).lower()
        return any(keyword in text for keyword in diagram_keywords)
    
    def _build_diagram_prompt(self, title: str, content: str, max_diagrams: int) -> str:
        """図解生成用のプロンプトを構築"""
        return f"""
あなたは技術記事の視覚化エキスパートです。以下の記事を分析して、読者の理解を深めるための図解を提案してください。

【記事タイトル】
{title}

【記事内容】
{content[:3000]}  # 最初の3000文字のみ

【指示】
1. 記事の内容を分析し、最大{max_diagrams}個の図解を提案してください
2. 各図解は記事の理解を深める重要な概念やプロセスを視覚化すること
3. 図解の種類：flowchart（フローチャート）、mindmap（マインドマップ）、sequence（シーケンス図）など
4. 挿入位置は記事の見出し（##）の直後を推奨

【出力形式】
以下のJSON形式で出力してください：

{{
  "diagrams": [
    {{
      "type": "flowchart",
      "title": "図解のタイトル",
      "mermaid_code": "flowchart TD\\n    A[開始] --> B[処理]\\n    B --> C[終了]",
      "insert_after_heading": "## 対象の見出し",
      "description": "この図解の説明"
    }}
  ]
}}

【重要】
- Mermaidコードは正確な構文で記述すること
- 日本語ラベルを使用すること
- 記事の内容に直接関連する図解のみ提案すること
- 不要な図解は提案しないこと
"""
    
    def _parse_diagram_response(self, response_text: str, article_content: str) -> List[DiagramSuggestion]:
        """図解生成レスポンスを解析"""
        try:
            import json
            
            # JSONブロックを探す
            json_match = re.search(r'```json\s*\n(.*?)\n```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # JSONブロックがない場合、全体をJSONとして解析
                json_str = response_text
            
            data = json.loads(json_str)
            diagrams = []
            
            for diagram_data in data.get("diagrams", []):
                # 挿入位置を計算
                insert_position = self._find_insert_position(
                    article_content, 
                    diagram_data.get("insert_after_heading", "")
                )
                
                diagram = DiagramSuggestion(
                    diagram_type=diagram_data.get("type", "flowchart"),
                    title=diagram_data.get("title", "図解"),
                    mermaid_code=diagram_data.get("mermaid_code", ""),
                    insert_position=insert_position,
                    description=diagram_data.get("description", "")
                )
                
                # Mermaidコードの基本的な検証
                if self._validate_mermaid_code(diagram.mermaid_code):
                    diagrams.append(diagram)
                else:
                    logger.warning(f"無効なMermaidコード: {diagram.title}")
            
            return diagrams
            
        except Exception as e:
            logger.error(f"図解レスポンス解析エラー: {e}")
            return []
    
    def _find_insert_position(self, content: str, target_heading: str) -> int:
        """指定された見出しの後の挿入位置を見つける"""
        lines = content.split('\n')
        
        if target_heading:
            for i, line in enumerate(lines):
                if line.strip() == target_heading.strip():
                    return i + 1
        
        # 見出しが見つからない場合は、記事の中間あたりに挿入
        return len(lines) // 2
    
    def _validate_mermaid_code(self, mermaid_code: str) -> bool:
        """Mermaidコードの基本的な検証"""
        if not mermaid_code or len(mermaid_code.strip()) < 10:
            return False
        
        # 基本的な構文チェック
        valid_types = ["flowchart", "graph", "mindmap", "sequenceDiagram", "classDiagram"]
        return any(diagram_type in mermaid_code for diagram_type in valid_types)
    
    def insert_diagrams_into_article(self, article_content: str, diagrams: List[DiagramSuggestion]) -> str:
        """記事に図解を挿入"""
        if not diagrams:
            return article_content
        
        lines = article_content.split('\n')
        
        # 挿入位置でソート（後ろから挿入して位置がずれないようにする）
        sorted_diagrams = sorted(diagrams, key=lambda d: d.insert_position, reverse=True)
        
        for diagram in sorted_diagrams:
            diagram_markdown = self._format_diagram_markdown(diagram)
            
            # 指定位置に挿入
            insert_pos = min(diagram.insert_position, len(lines))
            lines.insert(insert_pos, "")
            lines.insert(insert_pos + 1, diagram_markdown)
            lines.insert(insert_pos + 2, "")
        
        return '\n'.join(lines)
    
    def _format_diagram_markdown(self, diagram: DiagramSuggestion) -> str:
        """図解をMarkdown形式にフォーマット"""
        return f"""### {diagram.title}

{diagram.description}

```mermaid
{diagram.mermaid_code}
```"""