"""
OLLAMA Client - OLLAMA API를 통한 로컬 LLM 연결
병렬 처리를 위한 추가 LLM 백엔드
"""

import requests
import json
import logging
from typing import Optional, Dict, Any, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class OllamaConfig:
    """OLLAMA 설정"""
    base_url: str = "http://169.254.125.182:11434"
    model: str = "gpt-oss:20b"
    temperature: float = 0.9
    top_p: float = 0.95
    timeout: int = 300


class OllamaClient:
    """OLLAMA API 클라이언트"""

    def __init__(self, config: Optional[OllamaConfig] = None):
        self.config = config or OllamaConfig()
        self.session = requests.Session()
        self.call_count = 0
        self.total_tokens = 0
        self.is_connected = False

        # 연결 테스트
        self._test_connection()

    def _test_connection(self) -> None:
        """OLLAMA 서버 연결 테스트"""
        try:
            response = self.session.get(
                f"{self.config.base_url}/api/tags",
                timeout=5
            )
            if response.status_code == 200:
                models = response.json().get('models', [])
                logger.info(f"OLLAMA 연결 성공. 사용 가능한 모델: {len(models)}")
                logger.info(f"사용 모델: {self.config.model}")
                self.is_connected = True
            else:
                logger.warning(f"OLLAMA 연결 상태: {response.status_code}")
                self.is_connected = False
        except Exception as e:
            logger.warning(f"OLLAMA 연결 실패 - 폴백 모드 사용: {e}")
            self.is_connected = False

    def _get_fallback_response(self, prompt: str) -> str:
        """OLLAMA 없을 때의 폴백 응답 생성"""
        if "story" in prompt.lower() or "narrative" in prompt.lower():
            return "In the year 1900, a tale unfolds..."
        elif "psychology" in prompt.lower() or "emotion" in prompt.lower():
            return '{"emotion": "neutral", "motivation": "survival", "decision": "continue"}'
        elif "world" in prompt.lower() or "state" in prompt.lower():
            return '{"population": 51, "wealth": 5000, "tension": 0.3, "stability": 0.5}'
        else:
            return "A significant moment in the simulation unfolds..."

    def generate(self, prompt: str, max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """텍스트 생성 요청"""
        if not self.is_connected:
            logger.debug("OLLAMA 미연결 - 폴백 응답 사용")
            return {
                'status': 'fallback',
                'text': self._get_fallback_response(prompt),
                'tokens': 0
            }

        try:
            payload = {
                "model": self.config.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": self.config.temperature,
                    "top_p": self.config.top_p,
                }
            }

            if max_tokens:
                payload["options"]["num_predict"] = max_tokens

            logger.debug(f"OLLAMA 생성 요청: {self.config.model}")

            response = self.session.post(
                f"{self.config.base_url}/api/generate",
                json=payload,
                timeout=self.config.timeout
            )

            if response.status_code != 200:
                logger.error(f"OLLAMA 응답 오류: {response.status_code} - 폴백 사용")
                return {
                    'status': 'fallback',
                    'text': self._get_fallback_response(prompt),
                    'tokens': 0
                }

            result = response.json()
            self.call_count += 1

            # OLLAMA의 응답 형식 처리
            generated_text = result.get('response', '')

            logger.debug(f"OLLAMA 응답 성공")

            return {
                'status': 'success',
                'text': generated_text,
                'tokens': result.get('eval_count', 0)
            }

        except Exception as e:
            logger.error(f"OLLAMA 생성 요청 오류: {e} - 폴백 사용")
            return {
                'status': 'fallback',
                'text': self._get_fallback_response(prompt),
                'tokens': 0
            }

    def chat(self, messages: List[Dict[str, str]], max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """Chat 형식 요청"""
        if not self.is_connected:
            return {
                'status': 'fallback',
                'text': self._get_fallback_response(messages[-1].get('content', '')),
                'tokens': 0
            }

        try:
            payload = {
                "model": self.config.model,
                "messages": messages,
                "stream": False,
                "options": {
                    "temperature": self.config.temperature,
                    "top_p": self.config.top_p,
                }
            }

            if max_tokens:
                payload["options"]["num_predict"] = max_tokens

            response = self.session.post(
                f"{self.config.base_url}/api/chat",
                json=payload,
                timeout=self.config.timeout
            )

            if response.status_code != 200:
                logger.error(f"OLLAMA Chat 오류: {response.status_code}")
                prompt = messages[-1].get('content', '')
                return {
                    'status': 'fallback',
                    'text': self._get_fallback_response(prompt),
                    'tokens': 0
                }

            result = response.json()
            self.call_count += 1

            return {
                'status': 'success',
                'text': result.get('message', {}).get('content', ''),
                'tokens': result.get('eval_count', 0)
            }

        except Exception as e:
            logger.error(f"OLLAMA Chat 오류: {e}")
            prompt = messages[-1].get('content', '') if messages else ''
            return {
                'status': 'fallback',
                'text': self._get_fallback_response(prompt),
                'tokens': 0
            }

    def generate_json(self, prompt: str, max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """JSON 출력 강제"""
        json_prompt = f"""{prompt}

[응답 형식]
반드시 다음과 같은 JSON 형식으로 응답하세요:
{{
    "result": "...",
    "data": {{...}}
}}

JSON 응답:"""

        response = self.generate(json_prompt, max_tokens)

        if response['status'] not in ['success', 'fallback']:
            return response

        # JSON 파싱 시도
        try:
            text = response['text'].strip()
            if '{' in text:
                json_start = text.index('{')
                json_text = text[json_start:]
                json_end = json_text.rfind('}') + 1
                json_str = json_text[:json_end]
                data = json.loads(json_str)
                response['data'] = data
            else:
                response['data'] = {'text': text}
        except json.JSONDecodeError:
            logger.warning("JSON 파싱 실패, 원본 텍스트 반환")
            response['data'] = {'text': response['text']}

        return response

    def get_stats(self) -> Dict[str, Any]:
        """통계"""
        return {
            'calls': self.call_count,
            'total_tokens': self.total_tokens,
            'avg_tokens_per_call': (
                self.total_tokens / self.call_count
                if self.call_count > 0 else 0
            ),
            'model': self.config.model,
            'endpoint': self.config.base_url
        }


# 글로벌 클라이언트 인스턴스
_ollama_client: Optional[OllamaClient] = None


def get_ollama_client(config: Optional[OllamaConfig] = None) -> OllamaClient:
    """OLLAMA 클라이언트 싱글톤 반환"""
    global _ollama_client

    if _ollama_client is None:
        _ollama_client = OllamaClient(config)

    return _ollama_client
