"""
Multi-LLM Manager - 여러 LLM을 병렬로 사용하는 매니저
LMStudio와 OLLAMA를 동시에 활용하여 처리 속도 향상
"""

import logging
from typing import List, Dict, Any, Optional
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
import time

from infrastructure.llm_client import LMStudioClient, LMStudioConfig
from infrastructure.ollama_client import OllamaClient, OllamaConfig

logger = logging.getLogger(__name__)


@dataclass
class LLMTask:
    """LLM 작업"""
    task_id: str
    prompt: str
    max_tokens: Optional[int] = None
    task_type: str = "generate"  # "generate", "chat", "json"
    messages: Optional[List[Dict[str, str]]] = None


class MultiLLMManager:
    """멀티 LLM 매니저 - 여러 LLM을 병렬로 활용"""

    def __init__(self, use_lmstudio: bool = True, use_ollama: bool = True):
        self.clients = []
        self.client_names = []

        # LMStudio 클라이언트
        if use_lmstudio:
            try:
                lmstudio = LMStudioClient()
                if lmstudio.is_connected:
                    self.clients.append(lmstudio)
                    self.client_names.append("LMStudio")
                    logger.info("LMStudio 클라이언트 추가됨")
            except Exception as e:
                logger.warning(f"LMStudio 초기화 실패: {e}")

        # OLLAMA 클라이언트
        if use_ollama:
            try:
                ollama = OllamaClient()
                if ollama.is_connected:
                    self.clients.append(ollama)
                    self.client_names.append("OLLAMA")
                    logger.info("OLLAMA 클라이언트 추가됨")
            except Exception as e:
                logger.warning(f"OLLAMA 초기화 실패: {e}")

        if not self.clients:
            logger.warning("활성화된 LLM 클라이언트가 없습니다. 폴백 모드로 작동합니다.")
            # 폴백용 LMStudio 클라이언트 추가 (연결 안 되어도 됨)
            self.clients.append(LMStudioClient())
            self.client_names.append("LMStudio (fallback)")

        logger.info(f"총 {len(self.clients)}개 LLM 클라이언트 활성화: {', '.join(self.client_names)}")

    def process_single_task(self, task: LLMTask, client_index: int = 0) -> Dict[str, Any]:
        """단일 작업 처리"""
        client = self.clients[client_index % len(self.clients)]
        client_name = self.client_names[client_index % len(self.clients)]

        try:
            if task.task_type == "chat" and task.messages:
                result = client.chat(task.messages, task.max_tokens)
            elif task.task_type == "json":
                result = client.generate_json(task.prompt, task.max_tokens)
            else:
                # LMStudio는 complete, OLLAMA는 generate
                if hasattr(client, 'complete'):
                    result = client.complete(task.prompt, task.max_tokens)
                else:
                    result = client.generate(task.prompt, task.max_tokens)

            result['task_id'] = task.task_id
            result['client'] = client_name
            return result

        except Exception as e:
            logger.error(f"작업 {task.task_id} 처리 오류 ({client_name}): {e}")
            return {
                'task_id': task.task_id,
                'status': 'error',
                'error': str(e),
                'client': client_name,
                'text': '',
                'tokens': 0
            }

    def process_batch(self, tasks: List[LLMTask], max_workers: Optional[int] = None) -> List[Dict[str, Any]]:
        """배치 작업 병렬 처리"""
        if not tasks:
            return []

        # 기본 워커 수는 클라이언트 수 * 2
        if max_workers is None:
            max_workers = len(self.clients) * 2

        logger.info(f"배치 처리 시작: {len(tasks)}개 작업, {max_workers}개 워커")
        start_time = time.time()

        results = []

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # 작업을 클라이언트에 분산
            future_to_task = {}
            for i, task in enumerate(tasks):
                # 라운드 로빈 방식으로 클라이언트 할당
                client_index = i % len(self.clients)
                future = executor.submit(self.process_single_task, task, client_index)
                future_to_task[future] = task

            # 결과 수집
            for future in as_completed(future_to_task):
                task = future_to_task[future]
                try:
                    result = future.result()
                    results.append(result)
                except Exception as e:
                    logger.error(f"작업 {task.task_id} 실행 오류: {e}")
                    results.append({
                        'task_id': task.task_id,
                        'status': 'error',
                        'error': str(e),
                        'text': '',
                        'tokens': 0
                    })

        elapsed_time = time.time() - start_time
        logger.info(f"배치 처리 완료: {len(results)}개 결과, {elapsed_time:.2f}초 소요")

        # task_id 순서대로 정렬
        results.sort(key=lambda x: x.get('task_id', ''))

        return results

    def get_stats(self) -> Dict[str, Any]:
        """모든 클라이언트 통계"""
        stats = {
            'total_clients': len(self.clients),
            'active_clients': sum(1 for c in self.clients if c.is_connected),
            'clients': []
        }

        for i, client in enumerate(self.clients):
            client_stats = client.get_stats()
            client_stats['name'] = self.client_names[i]
            client_stats['connected'] = client.is_connected
            stats['clients'].append(client_stats)

        return stats

    def log_stats(self) -> None:
        """통계 로깅"""
        stats = self.get_stats()
        logger.info(
            f"멀티 LLM 통계: "
            f"총 클라이언트={stats['total_clients']}, "
            f"활성={stats['active_clients']}"
        )

        for client_stat in stats['clients']:
            logger.info(
                f"  [{client_stat['name']}] "
                f"연결={client_stat['connected']}, "
                f"호출={client_stat['calls']}, "
                f"토큰={client_stat['total_tokens']}"
            )


# 글로벌 매니저 인스턴스
_multi_llm_manager: Optional[MultiLLMManager] = None


def get_multi_llm_manager() -> MultiLLMManager:
    """멀티 LLM 매니저 싱글톤"""
    global _multi_llm_manager

    if _multi_llm_manager is None:
        _multi_llm_manager = MultiLLMManager()

    return _multi_llm_manager
