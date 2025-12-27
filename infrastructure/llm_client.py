"""
LLM Client - LMStudio API를 통한 로컬 LLM 연결
RTX 3090 x2에서 구동되는 LMStudio Gemma3를 사용
"""

import requests
import json
import logging
import subprocess
import platform
from typing import Optional, Dict, Any
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


def get_wsl_host_ip() -> str:
    """WSL 환경에서 Windows 호스트 IP를 자동으로 감지"""
    import os

    # 방법 0: .windows_ip 파일에서 읽기 (Task Scheduler로 저장된 IP)
    ip_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.windows_ip')
    if os.path.exists(ip_file):
        try:
            with open(ip_file, 'r') as f:
                host_ip = f.read().strip()
                if host_ip and not host_ip.startswith('127.'):
                    # 연결 테스트
                    import socket
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(1)
                    result = sock.connect_ex((host_ip, 1234))
                    sock.close()
                    if result == 0:
                        logger.info(f"Windows IP 파일에서 읽기 성공: {host_ip}")
                        return host_ip
                    else:
                        logger.debug(f"저장된 IP {host_ip}에서 연결 실패")
        except Exception as e:
            logger.debug(f".windows_ip 파일 읽기 실패: {e}")

    # 방법 1: WSL2의 호스트 IP 동적 감지
    # /etc/resolv.conf의 nameserver가 Windows 호스트 IP
    try:
        with open('/etc/resolv.conf', 'r') as f:
            for line in f:
                if line.strip().startswith('nameserver'):
                    host_ip = line.split()[1]
                    # 127.0.0.x는 건너뛰기
                    if not host_ip.startswith('127.'):
                        # 연결 테스트
                        import socket
                        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                        sock.settimeout(1)
                        result = sock.connect_ex((host_ip, 1234))
                        sock.close()
                        if result == 0:
                            logger.info(f"Windows 호스트 IP 감지 성공: {host_ip}")
                            return host_ip
                        else:
                            logger.debug(f"IP {host_ip}에서 포트 1234 연결 실패")
    except Exception as e:
        logger.debug(f"resolv.conf에서 호스트 IP 감지 실패: {e}")

    # 방법 1: 고정 IP 시도 (폴백)
    # 이전에 작동했던 IP 범위 시도
    fallback_ips = ["169.254.125.182", "172.18.176.1", "192.168.65.1"]
    for ip in fallback_ips:
        try:
            import socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex((ip, 1234))
            sock.close()
            if result == 0:
                logger.info(f"폴백 IP 연결 성공: {ip}")
                return ip
        except Exception as e:
            continue

    # WSL 환경인지 확인
    try:
        with open('/proc/version', 'r') as f:
            if 'microsoft' not in f.read().lower():
                # WSL이 아니면 localhost 반환
                return "127.0.0.1"
    except FileNotFoundError:
        return "127.0.0.1"

    # 방법 1: ip route로 기본 게이트웨이 확인
    try:
        result = subprocess.run(
            ['ip', 'route', 'show', 'default'],
            capture_output=True, text=True, timeout=5
        )
        if result.returncode == 0:
            # "default via 172.18.176.1 dev eth0" 형태에서 IP 추출
            parts = result.stdout.strip().split()
            if len(parts) >= 3 and parts[0] == 'default' and parts[1] == 'via':
                host_ip = parts[2]
                logger.info(f"WSL 호스트 IP 자동 감지: {host_ip}")
                return host_ip
    except Exception as e:
        logger.warning(f"ip route 명령 실패: {e}")

    # 방법 2: /etc/resolv.conf에서 nameserver 확인
    try:
        with open('/etc/resolv.conf', 'r') as f:
            for line in f:
                if line.startswith('nameserver'):
                    host_ip = line.split()[1]
                    # 127.0.0.x는 건너뛰기
                    if not host_ip.startswith('127.'):
                        logger.info(f"WSL 호스트 IP (resolv.conf): {host_ip}")
                        return host_ip
    except Exception as e:
        logger.warning(f"resolv.conf 읽기 실패: {e}")

    # 폴백: 기본 IP
    logger.warning("WSL 호스트 IP 감지 실패, localhost 사용")
    return "127.0.0.1"


def get_lmstudio_base_url(port: int = 1234) -> str:
    """LMStudio API 기본 URL 생성 (WSL 환경 자동 감지)"""
    host_ip = get_wsl_host_ip()
    return f"http://{host_ip}:{port}/v1"


@dataclass
class LMStudioConfig:
    """LMStudio 설정"""
    base_url: str = field(default_factory=lambda: get_lmstudio_base_url())
    model: str = "google/gemma-3-27b"
    temperature: float = 0.9
    top_p: float = 0.95
    max_tokens: int = 2048
    timeout: int = 300


class LMStudioClient:
    """LMStudio API 클라이언트"""

    def __init__(self, config: Optional[LMStudioConfig] = None):
        self.config = config or LMStudioConfig()
        self.session = requests.Session()
        self.call_count = 0
        self.total_tokens = 0
        self.is_connected = False

        # 연결 테스트를 메인 스레드에서 실행 (즉시 연결 확인)
        self._test_connection()

    def _test_connection(self) -> None:
        """LMStudio 서버 연결 테스트 (타임아웃 5초)"""
        try:
            response = self.session.get(
                f"{self.config.base_url}/models",
                timeout=5  # 5초로 연장
            )
            if response.status_code == 200:
                models = response.json()
                logger.info(f"LMStudio 연결 성공. 사용 가능한 모델: {len(models)}")
                logger.info(f"사용 모델: {self.config.model}")
                self.is_connected = True
            else:
                logger.warning(f"LMStudio 연결 상태: {response.status_code}")
                self.is_connected = False
        except requests.exceptions.Timeout:
            logger.warning("LMStudio 연결 타임아웃 - 폴백 모드 사용")
            self.is_connected = False
        except requests.exceptions.ConnectionError:
            logger.warning(
                f"LMStudio 연결 불가 - 폴백 모드 사용. "
                f"서버를 시작하려면: lmstudio start --model gemma-3-9b --port 1234"
            )
            self.is_connected = False
        except Exception as e:
            logger.warning(f"LMStudio 연결 테스트 실패: {e} - 폴백 모드 사용")
            self.is_connected = False

    def _get_fallback_response(self, prompt: str) -> str:
        """LMStudio 없을 때의 폴백 응답 생성"""
        # 간단한 더미 응답
        if "story" in prompt.lower() or "narrative" in prompt.lower():
            return "In the year 1900, a tale unfolds..."
        elif "psychology" in prompt.lower() or "emotion" in prompt.lower():
            return '{"emotion": "neutral", "motivation": "survival", "decision": "continue"}'
        elif "world" in prompt.lower() or "state" in prompt.lower():
            return '{"population": 51, "wealth": 5000, "tension": 0.3, "stability": 0.5}'
        else:
            return "A significant moment in the simulation unfolds..."

    def complete(self, prompt: str, max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """LLM 완성 요청 (Chat API 사용)"""
        # LMStudio 연결 안 되면 폴백 사용
        if not self.is_connected:
            logger.debug("LMStudio 미연결 - 폴백 응답 사용")
            return {
                'status': 'fallback',
                'text': self._get_fallback_response(prompt),
                'tokens': 0
            }

        try:
            # Chat API 사용 (completions 대신)
            messages = [{'role': 'user', 'content': prompt}]
            result = self.chat(messages, max_tokens)
            return result

        except Exception as e:
            logger.warning(f"LMStudio 오류 - 폴백 사용: {e}")
            return {
                'status': 'fallback',
                'text': self._get_fallback_response(prompt),
                'tokens': 0
            }

    def chat(self, messages: list, max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """Chat 형식 요청"""
        try:
            max_tokens = max_tokens or self.config.max_tokens

            payload = {
                "model": self.config.model,
                "messages": messages,
                "temperature": self.config.temperature,
                "top_p": self.config.top_p,
                "max_tokens": max_tokens,
                "stream": False
            }

            logger.debug(f"LMStudio Chat 요청: {self.config.model} (tokens: {max_tokens})")

            response = self.session.post(
                f"{self.config.base_url}/chat/completions",
                json=payload,
                timeout=self.config.timeout
            )

            if response.status_code != 200:
                logger.error(f"LMStudio 응답 오류: {response.status_code} - 폴백 사용")
                # 프롬프트 추출
                prompt = messages[-1].get('content', '') if messages else ''
                return {
                    'status': 'fallback',
                    'text': self._get_fallback_response(prompt),
                    'tokens': 0
                }

            result = response.json()
            self.call_count += 1
            self.total_tokens += result.get('usage', {}).get('total_tokens', 0)

            logger.debug(f"LMStudio 응답 성공 ({result.get('usage', {}).get('total_tokens', 0)} tokens)")

            return {
                'status': 'success',
                'text': result.get('choices', [{}])[0].get('message', {}).get('content', ''),
                'tokens': result.get('usage', {}).get('total_tokens', 0)
            }

        except Exception as e:
            logger.error(f"Chat 요청 오류: {e} - 폴백 사용")
            prompt = messages[-1].get('content', '') if messages else ''
            return {
                'status': 'fallback',
                'text': self._get_fallback_response(prompt),
                'tokens': 0
            }

    def generate_json(self, prompt: str, max_tokens: Optional[int] = None) -> Dict[str, Any]:
        """JSON 출력을 강제하는 요청"""
        try:
            # JSON 생성을 강제하기 위한 프롬프트 조정
            json_prompt = f"""{prompt}

[응답 형식]
반드시 다음과 같은 JSON 형식으로 응답하세요:
{{
    "result": "...",
    "data": {{...}}
}}

JSON 응답:"""

            response = self.complete(json_prompt, max_tokens)

            if response['status'] not in ['success', 'fallback']:
                return response

            # JSON 파싱 시도
            try:
                text = response['text'].strip()
                # JSON 부분만 추출
                if '{' in text:
                    json_start = text.index('{')
                    json_text = text[json_start:]
                    # 마지막 }찾기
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

        except Exception as e:
            logger.warning(f"JSON 생성 오류 - 폴백 사용: {e}")
            return {
                'status': 'fallback',
                'message': str(e),
                'text': '{}',
                'data': {}
            }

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

    def log_stats(self) -> None:
        """통계 로깅"""
        stats = self.get_stats()
        logger.info(
            f"LLM 통계: "
            f"호출={stats['calls']}, "
            f"총토큰={stats['total_tokens']}, "
            f"평균={stats['avg_tokens_per_call']:.0f}"
        )


# 글로벌 클라이언트 인스턴스
_llm_client: Optional[LMStudioClient] = None


def get_llm_client(config: Optional[LMStudioConfig] = None) -> LMStudioClient:
    """LLM 클라이언트 싱글톤 반환"""
    global _llm_client

    if _llm_client is None:
        _llm_client = LMStudioClient(config)

    return _llm_client


def set_llm_client(client: LMStudioClient) -> None:
    """LLM 클라이언트 설정"""
    global _llm_client
    _llm_client = client
