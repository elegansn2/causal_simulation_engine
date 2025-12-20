"""
설정 모듈
"""

import yaml
from pathlib import Path
from typing import Dict, Any, Optional

# 설정 파일 경로
CONFIG_DIR = Path(__file__).parent
LMSTUDIO_CONFIG_FILE = CONFIG_DIR / "lmstudio_config.yaml"


def load_lmstudio_config() -> Dict[str, Any]:
    """LMStudio 설정 로드"""
    if not LMSTUDIO_CONFIG_FILE.exists():
        # 기본 설정 반환
        return {
            'base_url': 'http://localhost:1234/v1',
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
    """LLM 설정 조회"""
    config = load_lmstudio_config()
    return config.get('llm_server', {})


def is_llm_enabled() -> bool:
    """LLM 사용 여부"""
    config = load_lmstudio_config()
    return config.get('simulation_defaults', {}).get('use_llm', True)
