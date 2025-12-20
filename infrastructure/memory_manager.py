"""
Memory Manager Agent
시뮬레이션 데이터의 메모리 효율적 관리
Context window 최적화, 캐싱, 압축
"""

import json
import zlib
import logging
from typing import Dict, List, Any, Optional, Set
from pathlib import Path
from collections import OrderedDict
from datetime import datetime

logger = logging.getLogger(__name__)


class MemoryManager:
    """메모리 효율적 관리"""

    def __init__(self, max_memory_mb: int = 512, cache_size: int = 100):
        self.max_memory_mb = max_memory_mb
        self.cache_size = cache_size
        self.cache: OrderedDict = OrderedDict()
        self.compressed_data: Dict[str, bytes] = {}
        self.memory_stats = {
            'current_usage_mb': 0,
            'cache_hits': 0,
            'cache_misses': 0,
            'compressions': 0
        }

    def get_memory_usage(self) -> float:
        """현재 메모리 사용량 추정 (MB)"""
        import sys
        total = 0
        total += sys.getsizeof(self.cache) / (1024 * 1024)
        total += sys.getsizeof(self.compressed_data) / (1024 * 1024)
        for data in self.cache.values():
            total += sys.getsizeof(data) / (1024 * 1024)
        self.memory_stats['current_usage_mb'] = total
        return total

    def should_compress(self) -> bool:
        """압축이 필요한지 판단"""
        usage = self.get_memory_usage()
        return usage > self.max_memory_mb * 0.7  # 70% 이상 사용 시

    def cache_data(self, key: str, data: Any) -> None:
        """데이터 캐싱"""
        # LRU 캐시 - 오래된 항목 제거
        if len(self.cache) >= self.cache_size:
            removed_key, _ = self.cache.popitem(last=False)
            logger.debug(f"Evicted cache: {removed_key}")

        self.cache[key] = data
        self.cache.move_to_end(key)  # 최근 항목으로 이동

    def get_cached_data(self, key: str) -> Optional[Any]:
        """캐시에서 데이터 조회"""
        if key in self.cache:
            self.memory_stats['cache_hits'] += 1
            self.cache.move_to_end(key)
            return self.cache[key]

        self.memory_stats['cache_misses'] += 1
        return None

    def compress_data(self, key: str, data: Any) -> None:
        """데이터 압축 저장"""
        json_str = json.dumps(data, ensure_ascii=False)
        compressed = zlib.compress(json_str.encode('utf-8'))
        self.compressed_data[key] = compressed
        self.memory_stats['compressions'] += 1

        # 캐시에서 제거 (메모리 절감)
        if key in self.cache:
            del self.cache[key]

        logger.debug(f"Compressed {key}: "
                     f"{len(json_str)} -> {len(compressed)} bytes")

    def decompress_data(self, key: str) -> Optional[Any]:
        """압축된 데이터 해제"""
        if key not in self.compressed_data:
            return None

        try:
            decompressed = zlib.decompress(self.compressed_data[key])
            data = json.loads(decompressed.decode('utf-8'))
            return data
        except Exception as e:
            logger.error(f"Failed to decompress {key}: {e}")
            return None

    def optimize_context(self, all_data: List[Dict[str, Any]],
                        max_tokens: int = 8000) -> List[Dict[str, Any]]:
        """Context window 최적화"""
        # 각 항목의 관련성 점수 계산 및 정렬
        scored_items = []

        for item in all_data:
            relevance = self._calculate_relevance(item)
            tokens = self._estimate_tokens(item)
            scored_items.append({
                'item': item,
                'relevance': relevance,
                'tokens': tokens
            })

        # 관련성으로 정렬
        scored_items.sort(key=lambda x: x['relevance'], reverse=True)

        # Token 제한 내에서 선택
        selected = []
        current_tokens = 0

        for scored in scored_items:
            if current_tokens + scored['tokens'] <= max_tokens:
                selected.append(scored['item'])
                current_tokens += scored['tokens']

        logger.debug(f"Selected {len(selected)}/{len(all_data)} items "
                     f"({current_tokens}/{max_tokens} tokens)")
        return selected

    def _calculate_relevance(self, item: Dict[str, Any]) -> float:
        """항목의 관련성 점수 계산"""
        relevance = 0.0

        # 최근성
        if 'timestamp' in item or 'turn' in item:
            relevance += 0.3

        # 중요도
        if 'importance' in item:
            importance_map = {'S': 1.0, 'A': 0.8, 'B': 0.6, 'C': 0.4}
            relevance += importance_map.get(item['importance'], 0.0) * 0.4

        # 활성성 (최근 수정)
        if 'last_updated' in item:
            relevance += 0.3

        return relevance

    def _estimate_tokens(self, item: Dict[str, Any]) -> int:
        """대략적인 토큰 수 추정"""
        json_str = json.dumps(item)
        # 대략 4 characters = 1 token
        return len(json_str) // 4

    def clear_cache(self) -> None:
        """캐시 전체 삭제"""
        self.cache.clear()
        logger.info("Cache cleared")

    def get_stats(self) -> Dict[str, Any]:
        """메모리 통계"""
        return {
            **self.memory_stats,
            'cache_size': len(self.cache),
            'compressed_items': len(self.compressed_data),
            'total_memory_mb': self.get_memory_usage()
        }

    def log_stats(self) -> None:
        """통계 로깅"""
        stats = self.get_stats()
        hit_rate = (stats['cache_hits'] / (stats['cache_hits'] +
                    stats['cache_misses']) * 100
                    if (stats['cache_hits'] + stats['cache_misses']) > 0
                    else 0)

        logger.info(f"Memory Stats: "
                   f"Usage={stats['total_memory_mb']:.2f}MB, "
                   f"Cache Size={stats['cache_size']}, "
                   f"Hit Rate={hit_rate:.1f}%, "
                   f"Compressions={stats['compressions']}")


class CompressionManager:
    """데이터 압축 전담"""

    def __init__(self, simulation_dir: Path):
        self.simulation_dir = simulation_dir
        self.compressed_dir = simulation_dir / "compressed"
        self.compressed_dir.mkdir(parents=True, exist_ok=True)

    def compress_old_turns(self, keep_recent: int = 10) -> int:
        """오래된 Turn 데이터 압축"""
        turns_dir = self.simulation_dir / "turns"
        if not turns_dir.exists():
            return 0

        turn_files = sorted(
            [f for f in turns_dir.glob("turn_*.json")],
            key=lambda x: int(x.stem.split('_')[1])
        )

        compressed_count = 0
        for turn_file in turn_files[:-keep_recent]:
            try:
                with open(turn_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # 핵심 정보만 추출
                summary = {
                    'turn': data.get('turn_number'),
                    'year': data.get('timestamp', {}).get('year'),
                    'key_events': data.get('events', [])[:5],  # 첫 5개만
                    'world_state_summary': {
                        'population': data.get('world_state', {}).get('population'),
                        'social_tension': data.get('world_state', {}).get('social_tension'),
                    },
                    'entity_count': len(data.get('entities', {}))
                }

                # 압축 저장
                compressed_path = self.compressed_dir / f"{turn_file.stem}.json.gz"
                with open(compressed_path, 'wb') as f:
                    compressed = zlib.compress(
                        json.dumps(summary, ensure_ascii=False).encode('utf-8')
                    )
                    f.write(compressed)

                turn_file.unlink()
                compressed_count += 1
                logger.info(f"Compressed {turn_file.name}")

            except Exception as e:
                logger.error(f"Failed to compress {turn_file.name}: {e}")

        return compressed_count

    def get_compression_stats(self) -> Dict[str, int]:
        """압축 통계"""
        turns_dir = self.simulation_dir / "turns"
        compressed_files = list(self.compressed_dir.glob("*.json.gz"))
        uncompressed_files = list(turns_dir.glob("turn_*.json")) if turns_dir.exists() else []

        return {
            'uncompressed_turns': len(uncompressed_files),
            'compressed_turns': len(compressed_files),
            'total_turns': len(uncompressed_files) + len(compressed_files)
        }
