#!/usr/bin/env python3
"""
アフィリエイトと記事途切れ問題の修正

1. 文末アフィリエイトのフォールバック処理追加
2. 小見出しの後にアフィリエイトを配置
3. 記事途切れ問題の修正
"""

import os
import re
import logging
from typing import Dict, Any, Optional, Tuple, List

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AffiliateContentFixer:
    """アフィリエイトとコンテンツ問題の修正クラス"""
    
    def __init__(self):
        self.amazon_tag = os.getenv("AMAZON_PARTNER_TAG", "diza36900-22")
    
    def fix_affiliate_insertion(self, content: str, title: str) -> str:
        """アフィリエイトセクションを小見出しの後に適切に挿入"""
        
        # 1. 文中アフィリエイト（70%地点の小見出し後）
        content_with_mid = self._insert_mid_affiliate_after_heading(content, title)
        
        # 2. 文末アフィリエイト（まとめ前の小見出し後）
        content_with_end = self._insert_end_affiliate_after_heading(content_with_mid, title)
        
        return content_with_end
    
    def _insert_mid_affiliate_after_heading(self, content: str, title: str) -> str:
        """記事の70%地点付近の小見出しの後に文中アフィリエイトを挿入"""
        lines = content.split('\n')
        total_lines = len(lines)
        target_line = int(total_lines * 0.7)  # 70%地点
        
        # 70%地点から前後に小見出しを探す
        heading_line = self._find_nearest_heading(lines, target_line)
        
        if heading_line is not None:
            # 小見出しの後に文中アフィリエイトを挿入
            mid_affiliate = self._generate_mid_affiliate_fallback(title)
            
            # 小見出しの次の行に挿入
            insert_pos = heading_line + 1
            
            # 空行があれば、その後に挿入
            while insert_pos < len(lines) and lines[insert_pos].strip() == '':
                insert_pos += 1
            
            lines.insert(insert_pos, '')
            lines.insert(insert_pos + 1, mid_affiliate)
            lines.insert(insert_pos + 2, '')
            
            logger.info("✅ 文中アフィリエイトを小見出し後に挿入しました")
        
        return '\n'.join(lines)
    
    def _insert_end_affiliate_after_heading(self, content: str, title: str) -> str:
        """まとめセクション前の小見出しの後に文末アフィリエイトを挿入"""
        lines = content.split('\n')
        
        # まとめセクションを探す
        summary_patterns = [
            r'^##\s*(まとめ|結論|終わり|おわり|最後に)',
            r'^###\s*(まとめ|結論|終わり|おわり|最後に)'
        ]
        
        summary_line = None
        for i, line in enumerate(lines):
            for pattern in summary_patterns:
                if re.match(pattern, line.strip(), re.IGNORECASE):
                    summary_line = i
                    break
            if summary_line is not None:
                break
        
        if summary_line is not None:
            # まとめセクションの前の小見出しを探す
            prev_heading = self._find_previous_heading(lines, summary_line)
            
            if prev_heading is not None:
                # その小見出しの後に文末アフィリエイトを挿入
                end_affiliate = self._generate_end_affiliate_fallback(title)
                
                # 小見出しの次の段落の後に挿入
                insert_pos = self._find_paragraph_end_after_heading(lines, prev_heading)
                
                lines.insert(insert_pos, '')
                lines.insert(insert_pos + 1, end_affiliate)
                lines.insert(insert_pos + 2, '')
                
                logger.info("✅ 文末アフィリエイトを小見出し後に挿入しました")
        
        return '\n'.join(lines)
    
    def _find_nearest_heading(self, lines: List[str], target_line: int) -> Optional[int]:
        """指定行の前後で最も近い小見出しを探す"""
        heading_pattern = r'^##\s+[^#]'  # ## で始まる小見出し
        
        # 前後10行の範囲で探す
        search_range = 10
        start = max(0, target_line - search_range)
        end = min(len(lines), target_line + search_range)
        
        closest_heading = None
        min_distance = float('inf')
        
        for i in range(start, end):
            if re.match(heading_pattern, lines[i].strip()):
                distance = abs(i - target_line)
                if distance < min_distance:
                    min_distance = distance
                    closest_heading = i
        
        return closest_heading
    
    def _find_previous_heading(self, lines: List[str], before_line: int) -> Optional[int]:
        """指定行より前の最後の小見出しを探す"""
        heading_pattern = r'^##\s+[^#]'  # ## で始まる小見出し
        
        for i in range(before_line - 1, -1, -1):
            if re.match(heading_pattern, lines[i].strip()):
                return i
        
        return None
    
    def _find_paragraph_end_after_heading(self, lines: List[str], heading_line: int) -> int:
        """小見出しの後の最初の段落の終わりを探す"""
        i = heading_line + 1
        
        # 空行をスキップ
        while i < len(lines) and lines[i].strip() == '':
            i += 1
        
        # 段落の終わりまで進む
        while i < len(lines) and lines[i].strip() != '' and not lines[i].startswith('#'):
            i += 1
        
        return i
    
    def _generate_mid_affiliate_fallback(self, title: str) -> str:
        """文中アフィリエイトのフォールバック生成"""
        products = [
            {
                "name": "Raspberry Pi 5 8GB",
                "description": "最新のシングルボードコンピューター。AI開発やIoTプロジェクトに最適。",
                "features": ["ARM Cortex-A76 クアッドコア", "8GB LPDDR4X-4267 SDRAM", "デュアル4Kディスプレイ出力"]
            },
            {
                "name": "NVIDIA Jetson Nano 開発者キット",
                "description": "エッジAI開発のためのコンパクトなAIコンピューター。",
                "features": ["128コア Maxwell GPU", "4GB 64-bit LPDDR4", "AI推論性能472 GFLOPS"]
            },
            {
                "name": "Google Nest Hub Max",
                "description": "AIアシスタント搭載のスマートディスプレイ。",
                "features": ["10インチ HD タッチスクリーン", "Google アシスタント内蔵", "ビデオ通話対応"]
            }
        ]
        
        affiliate_section = "## 💡 おすすめの関連ツール・商品\n\n"
        affiliate_section += "記事の内容をより深く理解し、実践するためのおすすめツールをご紹介します。\n\n"
        
        for i, product in enumerate(products, 1):
            search_query = product["name"].replace(" ", "%20")
            amazon_link = f"https://www.amazon.co.jp/s?k={search_query}&tag={self.amazon_tag}"
            
            affiliate_section += f"### {i}. {product['name']}\n\n"
            affiliate_section += f"{product['description']}\n\n"
            affiliate_section += "**主な特徴:**\n"
            for feature in product['features']:
                affiliate_section += f"- ✅ {feature}\n"
            affiliate_section += f"\n👉 [{product['name']}の詳細を見る]({amazon_link})\n\n"
        
        return affiliate_section
    
    def _generate_end_affiliate_fallback(self, title: str) -> str:
        """文末アフィリエイトのフォールバック生成"""
        products = [
            {
                "name": "Apple MacBook Air M3",
                "description": "最新のM3チップ搭載。AI開発やクリエイティブワークに最適なノートPC。",
                "features": ["M3チップ 8コアCPU", "最大24GBユニファイドメモリ", "最大22時間のバッテリー駆動"]
            },
            {
                "name": "Dell XPS 13 Plus",
                "description": "プレミアムなデザインと高性能を両立したウルトラブック。",
                "features": ["第13世代 Intel Core プロセッサー", "13.4インチ 3.5K OLED ディスプレイ", "最大32GB LPDDR5メモリ"]
            },
            {
                "name": "ASUS ROG Zephyrus G14",
                "description": "ゲーミングとクリエイティブワークを両立するハイパフォーマンスノート。",
                "features": ["AMD Ryzen 9 7940HS", "NVIDIA GeForce RTX 4070", "14インチ 2.5K 165Hz ディスプレイ"]
            },
            {
                "name": "Logitech MX Master 3S",
                "description": "プロフェッショナル向けワイヤレスマウス。精密な作業に最適。",
                "features": ["8000DPI Darkfieldセンサー", "最大70日間のバッテリー", "USB-C高速充電"]
            },
            {
                "name": "Sony WH-1000XM5",
                "description": "業界最高クラスのノイズキャンセリング機能搭載ヘッドホン。",
                "features": ["V1プロセッサー", "最大30時間再生", "マルチポイント接続"]
            }
        ]
        
        affiliate_section = "## 関連プロダクトピックアップ\n\n"
        affiliate_section += "今回の記事に関連する、おすすめの製品をピックアップしました。より効率的な作業環境の構築にお役立てください。\n\n"
        
        for i, product in enumerate(products, 1):
            search_query = product["name"].replace(" ", "%20")
            amazon_link = f"https://www.amazon.co.jp/s?k={search_query}&tag={self.amazon_tag}"
            
            affiliate_section += f"### {i}. {product['name']}\n\n"
            affiliate_section += f"{product['description']}\n\n"
            affiliate_section += "**主な特徴:**\n"
            for feature in product['features']:
                affiliate_section += f"- ✅ {feature}\n"
            affiliate_section += f"\n👉 [{product['name']}の詳細を見る]({amazon_link})\n\n"
        
        return affiliate_section
    
    def fix_content_truncation(self, content: str, title: str) -> str:
        """記事の途切れ問題を修正"""
        
        # 記事が途中で終わっているかチェック
        if self._is_content_truncated(content):
            logger.warning("記事が途中で途切れていることを検出しました")
            
            # 適切な終了を追加
            fixed_content = self._add_proper_ending(content, title)
            logger.info("✅ 記事の終了部分を修正しました")
            return fixed_content
        
        return content
    
    def _is_content_truncated(self, content: str) -> bool:
        """記事が途中で途切れているかチェック"""
        lines = content.strip().split('\n')
        if not lines:
            return True
        
        last_line = lines[-1].strip()
        
        # 途切れのパターン
        truncation_patterns = [
            r'[。、]$',  # 句読点で終わっていない
            r'[a-zA-Z]$',  # 英字で終わっている
            r'[0-9]$',  # 数字で終わっている
            r'[（\(]',  # 開き括弧で終わっている
            r'、$',  # 読点で終わっている
        ]
        
        # まとめセクションがあるかチェック
        has_summary = any(re.match(r'^##\s*(まとめ|結論|終わり|おわり|最後に)', line.strip(), re.IGNORECASE) for line in lines)
        
        # 最後の行が不自然に短い
        is_too_short = len(last_line) < 10
        
        # 途切れパターンに一致するか
        matches_pattern = any(re.search(pattern, last_line) for pattern in truncation_patterns)
        
        return not has_summary or is_too_short or matches_pattern
    
    def _add_proper_ending(self, content: str, title: str) -> str:
        """適切な記事の終了部分を追加"""
        
        # まとめセクションがない場合は追加
        if not re.search(r'^##\s*(まとめ|結論|終わり|おわり|最後に)', content, re.MULTILINE | re.IGNORECASE):
            
            summary_section = f"""

## まとめ

今回は「{title}」について詳しく解説しました。

AI技術は日々進歩しており、私たちの生活やビジネスに大きな影響を与えています。最新の情報をキャッチアップし、適切に活用することで、より効率的で創造的な作業が可能になります。

今後もAI技術の動向に注目し、実践的な活用方法を探っていきましょう。新しい技術を恐れず、積極的に取り入れることで、未来への準備を整えることができます。

皆さんも、ぜひ今回紹介した内容を参考に、AI技術を活用してみてください。
"""
            
            content += summary_section
        
        return content

def test_affiliate_content_fixer():
    """アフィリエイト・コンテンツ修正のテスト"""
    print("🧪 アフィリエイト・コンテンツ修正テスト")
    
    fixer = AffiliateContentFixer()
    
    # テスト用の記事コンテンツ
    test_content = """# AIが変える2025年のビジネス戦略

## はじめに

2025年、AI技術はビジネスの根幹を変えようとしています。

## AI技術の最新動向

最新のAI技術について詳しく見ていきましょう。

### 生成AI技術の進化

生成AI技術は2025年に入ってさらなる進化を遂げています。

## ビジネスへの実践的活用

AIをビジネスに活用する際の重要なポイントを見ていきましょう。

### カスタマーサービスの革新

AIチャットボットの進化により、24時間365日の高品質なカスタマーサポートが実現できます。

## 導入時の注意点

AI導入時には以下のセキュリティ対策が重要です。

### セキュリティ対策

データの暗号化やアクセス権限の管理が重要です"""
    
    test_title = "AIが変える2025年のビジネス戦略"
    
    print("\n📝 元の記事:")
    print(f"文字数: {len(test_content)}")
    lines_count = len(test_content.split('\n'))
    print(f"行数: {lines_count}")
    
    # 1. アフィリエイト挿入テスト
    print("\n🔗 アフィリエイト挿入テスト")
    content_with_affiliate = fixer.fix_affiliate_insertion(test_content, test_title)
    
    print(f"アフィリエイト挿入後の文字数: {len(content_with_affiliate)}")
    affiliate_lines = len(content_with_affiliate.split('\n'))
    print(f"アフィリエイト挿入後の行数: {affiliate_lines}")
    
    # 2. 記事途切れ修正テスト
    print("\n✂️ 記事途切れ修正テスト")
    final_content = fixer.fix_content_truncation(content_with_affiliate, test_title)
    
    print(f"最終的な文字数: {len(final_content)}")
    final_lines = len(final_content.split('\n'))
    print(f"最終的な行数: {final_lines}")
    
    # 結果の一部を表示
    print("\n📄 修正後の記事（最後の500文字）:")
    print("=" * 50)
    print(final_content[-500:])
    print("=" * 50)
    
    print("\n✅ テスト完了")
    
    return final_content

if __name__ == "__main__":
    test_affiliate_content_fixer()