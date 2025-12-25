"""
LLM Provider Factory
LLM 클라이언트 선택을 위한 통합 인터페이스
"""

import logging
from typing import Optional, Union, Dict, Any, List, Protocol, runtime_checkable
from enum import Enum

logger = logging.getLogger(__name__)


class LLMProvider(Enum):
    """사용 가능한 LLM 제공자"""
    LMSTUDIO = "lmstudio"
    CLAUDE_CODE = "claude_code"


@runtime_checkable
class LLMClientProtocol(Protocol):
    """LLM 클라이언트 인터페이스 프로토콜"""
    is_connected: bool

    def complete(self, prompt: str, max_tokens: Optional[int] = None) -> Dict[str, Any]: ...
    def chat(self, messages: List[Dict], max_tokens: Optional[int] = None) -> Dict[str, Any]: ...
    def generate_json(self, prompt: str, max_tokens: Optional[int] = None) -> Dict[str, Any]: ...
    def get_stats(self) -> Dict[str, Any]: ...
    def log_stats(self) -> None: ...


def create_llm_client(
    provider: Union[str, LLMProvider] = LLMProvider.LMSTUDIO,
    config: Optional[Dict[str, Any]] = None
) -> LLMClientProtocol:
    """
    LLM 클라이언트 팩토리 함수

    Args:
        provider: "lmstudio" 또는 "claude_code"
        config: 제공자별 설정

    Returns:
        LLM 클라이언트 인스턴스
    """
    if isinstance(provider, str):
        try:
            provider = LLMProvider(provider.lower())
        except ValueError:
            logger.warning(f"알 수 없는 provider: {provider}, LMStudio로 폴백")
            provider = LLMProvider.LMSTUDIO

    if provider == LLMProvider.LMSTUDIO:
        from .llm_client import LMStudioClient, LMStudioConfig

        if config:
            lm_config = LMStudioConfig(
                base_url=config.get('base_url', LMStudioConfig().base_url),
                model=config.get('model', 'google/gemma-3-27b'),
                temperature=config.get('temperature', 0.9),
                top_p=config.get('top_p', 0.95),
                max_tokens=config.get('max_tokens', 2048),
                timeout=config.get('timeout', 300)
            )
            return LMStudioClient(lm_config)
        return LMStudioClient()

    elif provider == LLMProvider.CLAUDE_CODE:
        from .claude_code_client import ClaudeCodeClient, ClaudeCodeConfig

        if config:
            cc_config = ClaudeCodeConfig(
                timeout=config.get('timeout', 300),
                model=config.get('model', 'sonnet'),
                max_tokens=config.get('max_tokens', 2048),
                system_prompt=config.get('system_prompt')
            )
            return ClaudeCodeClient(cc_config)
        return ClaudeCodeClient()

    else:
        raise ValueError(f"지원하지 않는 provider: {provider}")


def get_provider_from_config() -> LLMProvider:
    """설정 파일에서 활성 provider 가져오기"""
    try:
        from config import load_lmstudio_config
        config = load_lmstudio_config()
        provider_name = config.get('llm_provider', {}).get('active', 'lmstudio')
        return LLMProvider(provider_name.lower())
    except Exception as e:
        logger.warning(f"Provider 설정 로드 실패: {e}, LMStudio로 폴백")
        return LLMProvider.LMSTUDIO


def get_provider_config(provider: Union[str, LLMProvider]) -> Dict[str, Any]:
    """특정 provider의 설정 가져오기"""
    if isinstance(provider, str):
        provider = LLMProvider(provider.lower())

    try:
        from config import load_lmstudio_config, get_llm_config
        config = load_lmstudio_config()

        if provider == LLMProvider.CLAUDE_CODE:
            return config.get('claude_code', {
                'timeout': 300,
                'model': 'sonnet',
                'max_tokens': 2048
            })
        else:
            return get_llm_config()
    except Exception as e:
        logger.warning(f"Provider 설정 로드 실패: {e}")
        return {}
