"""
Disk I/O Manager Agent
파일 시스템 작업의 효율적 관리
시뮬레이션 데이터의 영속화
"""

import json
import asyncio
import logging
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from dataclasses import asdict
from enum import Enum

logger = logging.getLogger(__name__)


class EnumEncoder(json.JSONEncoder):
    """Enum을 JSON으로 직렬화하는 커스텀 인코더"""
    def default(self, obj):
        if isinstance(obj, Enum):
            return obj.value
        return super().default(obj)


class DiskIOManager:
    """파일 시스템 관리"""

    def __init__(self, base_simulation_dir: Path):
        self.base_dir = base_simulation_dir
        self._ensure_directory_structure()

    def _ensure_directory_structure(self) -> None:
        """시뮬레이션 디렉토리 구조 생성"""
        structure = {
            'entities': ['s_rank', 'a_rank', 'b_rank', 'c_rank', 'clusters'],
            'turns': [],
            'events': [],
            'world_state': [],
            'genealogy': [],
            'output': [],
            'checkpoints': [],
            'compressed': []
        }

        for parent, children in structure.items():
            parent_path = self.base_dir / parent
            parent_path.mkdir(parents=True, exist_ok=True)

            for child in children:
                if child:
                    (parent_path / child).mkdir(exist_ok=True)

        logger.info(f"Directory structure created at {self.base_dir}")

    def save_turn(self, turn_data: Dict[str, Any]) -> str:
        """Turn 데이터 저장"""
        turn_number = turn_data.get('turn_number', 0)
        turn_file = self.base_dir / 'turns' / f'turn_{turn_number:06d}.json'

        try:
            with open(turn_file, 'w', encoding='utf-8') as f:
                json.dump(turn_data, f, cls=EnumEncoder, ensure_ascii=False, indent=2)

            logger.info(f"Saved turn {turn_number} to {turn_file}")
            return str(turn_file)
        except Exception as e:
            logger.error(f"Failed to save turn {turn_number}: {e}")
            raise

    def load_turn(self, turn_number: int) -> Optional[Dict[str, Any]]:
        """Turn 데이터 로드"""
        turn_file = self.base_dir / 'turns' / f'turn_{turn_number:06d}.json'

        if not turn_file.exists():
            logger.warning(f"Turn file not found: {turn_file}")
            return None

        try:
            with open(turn_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load turn {turn_number}: {e}")
            return None

    def save_entity(self, entity_id: str, entity_data: Dict[str, Any]) -> str:
        """Entity 데이터 저장"""
        importance = entity_data.get('importance', 'C')
        # Enum을 문자열로 변환
        if isinstance(importance, Enum):
            importance = importance.value
        importance = str(importance).lower()

        # 중요도별 디렉토리에 저장
        importance_map = {
            's': 's_rank',
            'a': 'a_rank',
            'b': 'b_rank',
            'c': 'c_rank'
        }

        subdir = importance_map.get(importance, 'c_rank')
        entity_file = self.base_dir / 'entities' / subdir / f'{entity_id}.json'

        try:
            entity_file.parent.mkdir(parents=True, exist_ok=True)

            with open(entity_file, 'w', encoding='utf-8') as f:
                json.dump(entity_data, f, cls=EnumEncoder, ensure_ascii=False, indent=2)

            logger.debug(f"Saved entity {entity_id}")
            return str(entity_file)
        except Exception as e:
            logger.error(f"Failed to save entity {entity_id}: {e}")
            raise

    def load_entity(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """Entity 데이터 로드"""
        entities_dir = self.base_dir / 'entities'

        # 모든 랭크 디렉토리에서 찾기
        for rank_dir in entities_dir.iterdir():
            if rank_dir.is_dir():
                entity_file = rank_dir / f'{entity_id}.json'
                if entity_file.exists():
                    try:
                        with open(entity_file, 'r', encoding='utf-8') as f:
                            return json.load(f)
                    except Exception as e:
                        logger.error(f"Failed to load entity {entity_id}: {e}")
                        return None

        logger.warning(f"Entity not found: {entity_id}")
        return None

    def save_world_state(self, state_data: Dict[str, Any]) -> str:
        """World State 저장"""
        turn_number = state_data.get('as_of_turn', 0)
        state_file = self.base_dir / 'world_state' / f'world_{turn_number:06d}.json'

        try:
            with open(state_file, 'w', encoding='utf-8') as f:
                json.dump(state_data, f, cls=EnumEncoder, ensure_ascii=False, indent=2)

            logger.debug(f"Saved world state for turn {turn_number}")
            return str(state_file)
        except Exception as e:
            logger.error(f"Failed to save world state: {e}")
            raise

    def save_genealogy(self, genealogy_data: Dict[str, Any]) -> str:
        """계보 데이터 저장"""
        genealogy_file = self.base_dir / 'genealogy' / 'family_tree.json'

        try:
            genealogy_file.parent.mkdir(parents=True, exist_ok=True)

            with open(genealogy_file, 'w', encoding='utf-8') as f:
                json.dump(genealogy_data, f, cls=EnumEncoder, ensure_ascii=False, indent=2)

            logger.info("Saved genealogy")
            return str(genealogy_file)
        except Exception as e:
            logger.error(f"Failed to save genealogy: {e}")
            raise

    def load_genealogy(self) -> Optional[Dict[str, Any]]:
        """계보 데이터 로드"""
        genealogy_file = self.base_dir / 'genealogy' / 'family_tree.json'

        if not genealogy_file.exists():
            return None

        try:
            with open(genealogy_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load genealogy: {e}")
            return None

    def list_entities(self, importance: Optional[str] = None) -> List[str]:
        """Entity 목록 조회"""
        entities_dir = self.base_dir / 'entities'

        if importance:
            importance_map = {
                's': 's_rank',
                'a': 'a_rank',
                'b': 'b_rank',
                'c': 'c_rank'
            }
            search_dir = entities_dir / importance_map.get(importance.lower())
            if search_dir.exists():
                return [f.stem for f in search_dir.glob('*.json')]
        else:
            entities = []
            for rank_dir in entities_dir.iterdir():
                if rank_dir.is_dir():
                    entities.extend([f.stem for f in rank_dir.glob('*.json')])
            return entities

        return []

    def create_checkpoint(self, snapshot_data: Dict[str, Any]) -> str:
        """체크포인트 생성"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        checkpoint_path = self.base_dir / 'checkpoints' / f'checkpoint_{timestamp}'

        try:
            checkpoint_path.mkdir(parents=True, exist_ok=True)

            # 전체 스냅샷 저장
            snapshot_file = checkpoint_path / 'snapshot.json'
            with open(snapshot_file, 'w', encoding='utf-8') as f:
                json.dump(snapshot_data, f, cls=EnumEncoder, ensure_ascii=False, indent=2)

            # 메타데이터
            meta = {
                'timestamp': timestamp,
                'turn_number': snapshot_data.get('turn_number'),
                'year': snapshot_data.get('timestamp', {}).get('year'),
                'entity_count': len(snapshot_data.get('entities', {}))
            }

            meta_file = checkpoint_path / 'meta.json'
            with open(meta_file, 'w', encoding='utf-8') as f:
                json.dump(meta, f, cls=EnumEncoder, ensure_ascii=False, indent=2)

            logger.info(f"Created checkpoint at {checkpoint_path}")
            return str(checkpoint_path)

        except Exception as e:
            logger.error(f"Failed to create checkpoint: {e}")
            raise

    def load_checkpoint(self, checkpoint_dir: str) -> Optional[Dict[str, Any]]:
        """체크포인트 로드"""
        checkpoint_path = Path(checkpoint_dir)
        snapshot_file = checkpoint_path / 'snapshot.json'

        if not snapshot_file.exists():
            logger.warning(f"Snapshot not found: {snapshot_file}")
            return None

        try:
            with open(snapshot_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load checkpoint: {e}")
            return None

    def list_checkpoints(self) -> List[Dict[str, Any]]:
        """사용 가능한 체크포인트 목록"""
        checkpoints_dir = self.base_dir / 'checkpoints'

        if not checkpoints_dir.exists():
            return []

        checkpoints = []
        for checkpoint_dir in sorted(checkpoints_dir.iterdir(), reverse=True):
            if checkpoint_dir.is_dir():
                meta_file = checkpoint_dir / 'meta.json'
                if meta_file.exists():
                    try:
                        with open(meta_file, 'r', encoding='utf-8') as f:
                            meta = json.load(f)
                        meta['path'] = str(checkpoint_dir)
                        checkpoints.append(meta)
                    except Exception as e:
                        logger.error(f"Failed to read checkpoint meta: {e}")

        return checkpoints

    def get_latest_checkpoint(self) -> Optional[Dict[str, Any]]:
        """최신 체크포인트 조회"""
        checkpoints = self.list_checkpoints()
        return checkpoints[0] if checkpoints else None

    def save_output(self, filename: str, content: str) -> str:
        """출력 파일 저장"""
        output_file = self.base_dir / 'output' / filename

        try:
            output_file.parent.mkdir(parents=True, exist_ok=True)

            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(content)

            logger.info(f"Saved output to {output_file}")
            return str(output_file)
        except Exception as e:
            logger.error(f"Failed to save output {filename}: {e}")
            raise

    def get_simulation_stats(self) -> Dict[str, Any]:
        """시뮬레이션 통계"""
        turns_dir = self.base_dir / 'turns'
        entities_dir = self.base_dir / 'entities'

        turn_count = len(list(turns_dir.glob('turn_*.json'))) if turns_dir.exists() else 0
        entity_count = len(self.list_entities())

        total_size_mb = sum(
            f.stat().st_size for f in self.base_dir.rglob('*') if f.is_file()
        ) / (1024 * 1024)

        return {
            'turn_count': turn_count,
            'entity_count': entity_count,
            'total_size_mb': round(total_size_mb, 2),
            'checkpoint_count': len(self.list_checkpoints())
        }


class AsyncDiskIOManager(DiskIOManager):
    """비동기 파일 I/O 지원 (확장 버전)"""

    async def save_entities_batch(self, entities: List[Dict[str, Any]]) -> List[str]:
        """여러 Entity를 배치로 저장"""
        tasks = [self._save_entity_async(entity) for entity in entities]
        return await asyncio.gather(*tasks)

    async def _save_entity_async(self, entity_data: Dict[str, Any]) -> str:
        """비동기 Entity 저장"""
        entity_id = entity_data.get('id')

        def _save():
            return self.save_entity(entity_id, entity_data)

        # 동기 작업을 스레드풀에서 실행
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, _save)

    async def load_entities_batch(self, entity_ids: List[str]) -> Dict[str, Dict[str, Any]]:
        """여러 Entity를 배치로 로드"""
        tasks = [self._load_entity_async(eid) for eid in entity_ids]
        results = await asyncio.gather(*tasks)
        return {eid: entity for eid, entity in zip(entity_ids, results)}

    async def _load_entity_async(self, entity_id: str) -> Optional[Dict[str, Any]]:
        """비동기 Entity 로드"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.load_entity, entity_id)
