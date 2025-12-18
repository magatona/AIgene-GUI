#!/usr/bin/env python3
"""
ファクトチェックAIシステム

Claude 4.5とウェブサーチを使用して記事の事実確認を行い、
誤りがあれば自動修正します。
"""

import os
import logging
import re
from typing import Dict, List, Optional, Tuple
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)


class FactChecker:
    """ファクトチェッククラス"""
    
    def __init__(self):
        """初期化"""
        # 両方の環境変数名に対応（ANTHROPIC_API_KEY または CLAUDE4_API_KEY または CLAUDE_API_KEY）
        self.anthropic_api_key = (
            os.getenv('ANTHROPIC_API_KEY') or 
            os.getenv('CLAUDE4_API_KEY') or 
            os.getenv('CLAUDE_API_KEY')
        )
        if not self.anthropic_api_key:
            raise ValueError("ANTHROPIC_API_KEY, CLAUDE4_API_KEY, または CLAUDE_API_KEY 環境変数が設定されていません")
        
        self.perplexity_api_key = os.getenv('PERPLEXITY_API_KEY')
        if not self.perplexity_api_key:
            logger.warning("PERPLEXITY_API_KEY未設定。ウェブサーチ機能が制限されます。")
        
        logger.info("ファクトチェッカーを初期化しました (Claude 4.5 + Web Search)")
    
    def check_and_correct_facts(self, title: str, content: str) -> Tuple[str, Dict]:
        """記事の事実確認を行い、必要に応じて修正する"""
        try:
            logger.info("🔍 ファクトチェック開始...")
            
            # 1. 重要な主張を抽出
            claims = self._extract_key_claims(content)
            
            if not claims:
                logger.info("✅ ファクトチェック対象の主張が見つかりませんでした")
                return content, {'checked': False, 'corrections': 0, 'claims': []}
            
            logger.info(f"📝 {len(claims)}個の主張を抽出しました")
            
            # 2. 各主張をウェブサーチで検証
            verified_claims = self._verify_claims_with_search(claims)
            
            # 3. 誤りがあれば修正
            corrected_content, corrections = self._apply_corrections(content, verified_claims)
            
            result = {
                'checked': True,
                'corrections': corrections,
                'claims': len(claims),
                'verified': len([c for c in verified_claims if c['verified']]),
                'corrected': len([c for c in verified_claims if c.get('needs_correction')])
            }
            
            if corrections > 0:
                logger.info(f"✅ ファクトチェック完了: {corrections}箇所を修正しました")
            else:
                logger.info("✅ ファクトチェック完了: 修正不要でした")
            
            return corrected_content, result
            
        except Exception as e:
            logger.error(f"ファクトチェックエラー: {e}")
            return content, {'checked': False, 'error': str(e)}
    
    def _extract_key_claims(self, content: str) -> List[Dict]:
        """記事から検証すべき重要な主張を抽出（適度な数に制限）"""
        try:
            import anthropic
            
            client = anthropic.Anthropic(api_key=self.anthropic_api_key)
            
            prompt = f"""
以下の記事から、ファクトチェックが必要な重要な主張を抽出してください。

【抽出基準】
- 数値データ（価格、性能、日付など）
- 製品・サービスの具体的な機能や仕様
- 技術的な事実（「〜ができる」「〜を搭載」など）
- 重要度が高い主張のみ（一般的な説明は除外）
- 検証可能な事実のみ（主観的な意見は除外）

【除外するもの】
- 主観的な意見や感想（「便利です」「おすすめです」など）
- 一般的な説明や定義
- 「〜と言われています」「〜と考えられます」などの推測表現
- 「レビューによれば」「一般的に」などの曖昧な表現
- 重要度が低い細かい情報
- 普遍的な知識（「水は100度で沸騰する」など）

【重要】
- 明確に検証可能な事実のみを抽出
- 推測や意見は除外
- 最も重要な主張に絞る

記事内容:
{content[:3000]}

出力形式（最大3個まで、重要度の高い順）:
1. [主張の内容]
2. [主張の内容]
3. [主張の内容]
"""
            
            message = client.messages.create(
                model="claude-sonnet-4-20250514",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            response_text = message.content[0].text
            claims = []
            
            for line in response_text.split('\n'):
                line = line.strip()
                if re.match(r'^\d+\.', line):
                    claim_text = re.sub(r'^\d+\.\s*', '', line).strip()
                    if claim_text:
                        claims.append({'text': claim_text, 'original': claim_text})
            
            return claims[:3]  # 最大3個に制限（重要な主張のみ）
            
        except Exception as e:
            logger.error(f"主張抽出エラー: {e}")
            return []
    
    def _verify_claims_with_search(self, claims: List[Dict]) -> List[Dict]:
        """ウェブサーチを使って主張を検証"""
        verified_claims = []
        
        for claim in claims:
            try:
                # Perplexityで検証
                verification = self._search_and_verify(claim['text'])
                
                claim['verified'] = verification['verified']
                claim['confidence'] = verification['confidence']
                claim['correction'] = verification.get('correction')
                claim['needs_correction'] = verification.get('needs_correction', False)
                
                verified_claims.append(claim)
                
            except Exception as e:
                logger.warning(f"主張の検証エラー: {e}")
                claim['verified'] = True  # エラー時は修正しない
                claim['confidence'] = 'unknown'
                verified_claims.append(claim)
        
        return verified_claims
    
    def _search_and_verify(self, claim: str) -> Dict:
        """Perplexityで検索して主張を検証"""
        if not self.perplexity_api_key:
            return {'verified': True, 'confidence': 'unknown'}
        
        try:
            import requests
            
            headers = {
                'Authorization': f'Bearer {self.perplexity_api_key}',
                'Content-Type': 'application/json'
            }
            
            data = {
                'model': 'llama-3.1-sonar-large-128k-online',
                'messages': [
                    {
                        'role': 'user',
                        'content': f"""
以下の主張が正確かどうか、最新の信頼できる情報源を検索して検証してください。

主張: {claim}

【検証基準】
1. 明らかに誤っている場合のみ「誤り」と判定
2. 微妙な表現の違いや推測表現は許容
3. 最新情報を優先（2025年時点）
4. 公式情報や信頼できる情報源を重視
5. 不確実な場合は「不明」と判定

【判定ガイドライン】
- 数値や日付が明確に間違っている → 誤り
- 機能や仕様が実際と異なる → 誤り
- 表現が曖昧だが大筋で正しい → 正確
- 検証できる情報源がない → 不明

出力形式:
判定: [正確/誤り/不明]
信頼度: [高/中/低]
理由: [判定の根拠を簡潔に]
修正案: [誤りの場合のみ、正しい情報を具体的に]
"""
                    }
                ],
                'temperature': 0.1,  # より保守的に
                'max_tokens': 600
            }
            
            response = requests.post(
                'https://api.perplexity.ai/chat/completions',
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                response_text = result['choices'][0]['message']['content']
                
                # レスポンスを解析（より厳格に）
                is_inaccurate = '判定: 誤り' in response_text or '判定:誤り' in response_text
                is_accurate = '判定: 正確' in response_text or '判定:正確' in response_text
                is_unknown = '判定: 不明' in response_text or '判定:不明' in response_text
                
                # 不明な場合は修正しない（保守的なアプローチ）
                if is_unknown:
                    verified = True
                    confidence = 'low'
                elif is_inaccurate:
                    verified = False
                    confidence = 'high' if '信頼度: 高' in response_text or '信頼度:高' in response_text else 'medium'
                else:
                    verified = True
                    confidence = 'high' if '信頼度: 高' in response_text or '信頼度:高' in response_text else 'medium'
                
                correction = None
                needs_correction = False
                
                # 明確に誤りと判定され、修正案がある場合のみ修正
                if is_inaccurate and '修正案:' in response_text:
                    correction_match = re.search(r'修正案:\s*(.+?)(?:\n|$)', response_text, re.DOTALL)
                    if correction_match:
                        correction = correction_match.group(1).strip()
                        # 修正案が具体的で有用な場合のみ適用
                        if len(correction) > 10 and correction != claim:
                            needs_correction = True
                            logger.info(f"🔧 修正提案: {claim[:50]}... → {correction[:50]}...")
                
                return {
                    'verified': verified,
                    'confidence': confidence,
                    'correction': correction,
                    'needs_correction': needs_correction
                }
            else:
                logger.warning(f"Perplexity API エラー: {response.status_code}")
                return {'verified': True, 'confidence': 'unknown'}
                
        except Exception as e:
            logger.warning(f"ウェブサーチエラー: {e}")
            return {'verified': True, 'confidence': 'unknown'}
    
    def _apply_corrections(self, content: str, verified_claims: List[Dict]) -> Tuple[str, int]:
        """検証結果に基づいて記事を修正"""
        corrected_content = content
        corrections = 0
        
        for claim in verified_claims:
            if claim.get('needs_correction') and claim.get('correction'):
                try:
                    # 元の主張を修正案で置換
                    original = claim['original']
                    correction = claim['correction']
                    
                    # 柔軟なマッチング（部分一致）
                    if original in corrected_content:
                        corrected_content = corrected_content.replace(original, correction)
                        corrections += 1
                        logger.info(f"📝 修正: {original[:50]}... → {correction[:50]}...")
                    
                except Exception as e:
                    logger.warning(f"修正適用エラー: {e}")
        
        return corrected_content, corrections


# テスト用コード
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    def test_fact_checker():
        print("ファクトチェッカーテスト")
        try:
            checker = FactChecker()
            
            test_title = "2025年最新のAI技術動向"
            test_content = """
# 2025年最新のAI技術動向

## はじめに
2025年、AI技術は急速に進化しています。

## 主要な動向
- GPT-5は2024年12月にリリースされました
- Claude 4.5は最大200Kトークンのコンテキストウィンドウを持ちます
- Gemini 2.5は画像生成機能を搭載しています

## まとめ
AI技術の進化は止まりません。
"""
            
            corrected_content, result = checker.check_and_correct_facts(test_title, test_content)
            
            print("\n✅ テスト完了")
            print(f"チェック結果: {result}")
            print(f"\n修正後の内容:\n{corrected_content}")
            
        except Exception as e:
            print(f"❌ テスト失敗: {e}")
    
    test_fact_checker()
