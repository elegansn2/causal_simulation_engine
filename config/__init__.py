"""
설정 모듈
"""

import yaml
from pathlib import Path
from typing import Dict, Any, Optional

# 설정 파일 경로
CONFIG_DIR = Path(__file__).parent
LMSTUDIO_CONFIG_FILE = CONFIG_DIR / "lmstudio_config.yaml"


def _get_default_base_url() -> str:
    """기본 LMStudio URL (WSL 자동 감지)"""
    try:
        from infrastructure.llm_client import get_lmstudio_base_url
        return get_lmstudio_base_url()
    except ImportError:
        return 'http://localhost:1234/v1'


def load_lmstudio_config() -> Dict[str, Any]:
    """LMStudio 설정 로드"""
    if not LMSTUDIO_CONFIG_FILE.exists():
        # 기본 설정 반환 (WSL 호스트 IP 자동 감지)
        return {
            'base_url': _get_default_base_url(),
            'model': 'gemma3',
            'temperature': 0.9,
            'top_p': 0.95,
            'max_tokens': 2048,
            'timeout': 300,
            'use_llm': True
        }

    try:
        with open(LMSTUDIO_CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = yaml.safe_load(f)
        return config or {}
    except Exception as e:
        print(f"설정 로드 오류: {e}")
        return {}


def get_llm_config() -> Dict[str, Any]:
    """LLM 설정 조회 (auto URL 처리 포함)"""
    config = load_lmstudio_config()
    llm_config = config.get('llm_server', {})

    # base_url이 "auto"인 경우 WSL 호스트 IP 자동 감지
    if llm_config.get('base_url') == 'auto':
        port = llm_config.get('port', 1234)
        try:
            from infrastructure.llm_client import get_lmstudio_base_url
            llm_config['base_url'] = get_lmstudio_base_url(port)
        except ImportError:
            llm_config['base_url'] = f'http://localhost:{port}/v1'

    return llm_config


def is_llm_enabled() -> bool:
    """LLM 사용 여부"""
    config = load_lmstudio_config()
    return config.get('simulation_defaults', {}).get('use_llm', True)


def get_active_provider() -> str:
    """활성 LLM provider 조회"""
    config = load_lmstudio_config()
    return config.get('llm_provider', {}).get('active', 'lmstudio')


def get_claude_code_config() -> Dict[str, Any]:
    """Claude Code CLI 설정 조회"""
    config = load_lmstudio_config()
    return config.get('claude_code', {
        'timeout': 300,
        'model': 'sonnet',
        'max_tokens': 2048
    })
