"""
Claude Code Subprocess Client
Claude CLI를 subprocess로 호출하여 LLM 기능 사용 (API 미사용)
"""

import subprocess
import json
import re
import logging
import shutil
from typing import Optional, Dict, Any, List
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class ClaudeCodeConfig:
    """Claude Code 클라이언트 설정"""
    timeout: int = 300
    model: str = "sonnet"  # sonnet, opus, haiku
    max_tokens: int = 2048
    system_prompt: Optional[str] = None


class ClaudeCodeClient:
    """Claude Code CLI 기반 LLM 클라이언트"""

    def __init__(self, config: Optional[ClaudeCodeConfig] = None):
        self.config = config or ClaudeCodeConfig()
        self.call_count = 0
        self.total_tokens_estimated = 0
        self.is_connected = False

        # Claude CLI 가용성 테스트
        self._test_connection()

    def _test_connection(self) -> None:
        """Claude CLI 가용성 테스트"""
        try:
            claude_path = shutil.which('claude')
            if claude_path:
                result = subprocess.run(
                    ['claude', '--version'],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                if result.returncode == 0:
                    version_info = result.stdout.strip()
                    logger.info(f"Claude Code CLI 사용 가능: {version_info}")
                    self.is_connected = True
                else:
                    logger.warning("Claude CLI 발견되었으나 버전 확인 실패")
                    self.is_connected = False
            else:
                logger.warning("Claude CLI가 PATH에 없음")
                self.is_connected = False
        except subprocess.TimeoutExpired:
            logger.warning("Claude CLI 버전 확인 타임아웃")
            self.is_connected = False
        except Exception as e:
            logger.warning(f"Claude CLI 확인 실패: {e}")
            self.is_connected = False

    def _get_fallback_response(self, prompt: str) -> str:
        """Claude 미연결 시 폴백 응답"""
        if "story" in prompt.lower() or "narrative" in prompt.lower() or "서사" in prompt:
            return "In the year 1900, a tale unfolds..."
        elif "psychology" in prompt.lower() or "emotion" in prompt.lower() or "심리" in prompt:
            return '{"emotion": "neutral", "motivation": "survival", "decision": "continue"}'
        elif "world" in prompt.lower() or "state" in prompt.lower() or "세계" in prompt:
            return '{"population": 51, "wealth": 5000, "tension": 0.3, "stability": 0.5}'
        else:
            return "A significant moment in the simulation unfolds..."

    def _estimate_tokens(self, text: str) -> int:
        """토큰 수 추정 (대략적인 근사치)"""
        # 한국어/혼합 텍스트: ~2-3 chars/token
        return len(text) // 3

    def _run_claude(self, prompt: str, system_prompt: Optional[str] = None) -> Dict[str, Any]:
        """Claude CLI 실행 및 결과 반환"""
        if not self.is_connected:
            logger.debug("Claude CLI 미연결 - 폴백 응답 사용")
            return {
                'status': 'fallback',
                'text': self._get_fallback_response(prompt),
                'tokens': 0
            }

        try:
            # 명령어 구성
            cmd = ['claude', '-p', prompt, '--output-format', 'json']

            if system_prompt:
                cmd.extend(['--system-prompt', system_prompt])

            if self.config.model:
                cmd.extend(['--model', self.config.model])

            logger.debug(f"Claude CLI 실행: model={self.config.model}, timeout={self.config.timeout}s")

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.config.timeout
            )

            if result.returncode != 0:
                logger.error(f"Claude CLI 오류: {result.stderr}")
                return {
                    'status': 'error',
                    'text': self._get_fallback_response(prompt),
                    'tokens': 0,
                    'error': result.stderr
                }

            # JSON 출력 파싱
            try:
                output = json.loads(result.stdout)
                response_text = output.get('result', result.stdout)
            except json.JSONDecodeError:
                # JSON이 아니면 stdout 그대로 사용
                response_text = result.stdout.strip()

            self.call_count += 1
            tokens = self._estimate_tokens(prompt + response_text)
            self.total_tokens_estimated += tokens

            logger.debug(f"Claude CLI 응답 성공 (추정 토큰: {tokens})")

            return {
                'status': 'success',
                'text': response_text,
                'tokens': tokens
            }

        except subprocess.TimeoutExpired:
            logger.warning(f"Claude CLI 타임아웃 ({self.config.timeout}초)")
            return {
                'status': 'timeout',
                'text': self._get_fallback_response(prompt),
                'tokens': 0
            }
        except Exception as e:
            logger.error(f"Claude CLI 실행 오류: {e}")
            return {
                'status': 'error',
                'text': self._get_fallback_response(prompt),
                'tokens': 0,
                'error': str(e)
            }

    def complete(self, prompt: str, max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """LLM 완성 요청"""
        return self._run_claude(prompt)

    def chat(self, messages: List[Dict], max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """Chat 형식 요청 (단일 프롬프트로 변환)"""
        prompt_parts = []
        system_prompt = None

        for msg in messages:
            role = msg.get('role', 'user')
            content = msg.get('content', '')

            if role == 'system':
                system_prompt = content
            elif role == 'user':
                prompt_parts.append(content)
            elif role == 'assistant':
                prompt_parts.append(f"[이전 응답]: {content}")

        full_prompt = "\n\n".join(prompt_parts)
        return self._run_claude(full_prompt, system_prompt)

    def generate_json(self, prompt: str, max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """JSON 출력 생성"""
        json_prompt = f"""{prompt}

[응답 형식]
반드시 유효한 JSON만 응답하세요. 마크다운이나 설명 없이 JSON 객체만 출력하세요.

JSON 응답:"""

        response = self.complete(json_prompt, max_tokens)

        if response['status'] not in ['success', 'fallback']:
            return response

        # 응답에서 JSON 파싱
        try:
            text = response['text'].strip()

            # 마크다운 코드 블록 제거
            text = re.sub(r'```(?:json)?\s*', '', text)
            text = re.sub(r'```\s*$', '', text)
            text = text.strip()

            # JSON 객체 찾기
            if '{' in text:
                json_start = text.index('{')
                json_text = text[json_start:]
                # 마지막 } 찾기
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
        """통계 반환"""
        return {
            'calls': self.call_count,
            'total_tokens': self.total_tokens_estimated,
            'avg_tokens_per_call': (
                self.total_tokens_estimated / self.call_count
                if self.call_count > 0 else 0
            ),
            'model': f"claude-{self.config.model}",
            'endpoint': 'subprocess'
        }

    def log_stats(self) -> None:
        """통계 로깅"""
        stats = self.get_stats()
        logger.info(
            f"LLM 통계: "
            f"호출={stats['calls']}, "
            f"토큰(추정)={stats['total_tokens']}, "
            f"평균={stats['avg_tokens_per_call']:.0f}"
        )
