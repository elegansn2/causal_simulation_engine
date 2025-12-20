"""
Graph Database Manager Agent
Entity 관계, 인과 그래프의 저장/조회/분석
복잡한 관계 네트워크의 효율적 관리
"""

import logging
from typing import Dict, List, Set, Optional, Tuple
from dataclasses import dataclass, asdict
from collections import defaultdict, deque
import networkx as nx

logger = logging.getLogger(__name__)


class EntityGraphManager:
    """Entity 관계 그래프 관리"""

    def __init__(self):
        self.graph = nx.DiGraph()
        self.entities_metadata: Dict[str, Dict] = {}

    def add_entity(self, entity_id: str, attributes: Dict) -> None:
        """Entity 노드 추가"""
        self.graph.add_node(entity_id, **attributes)
        self.entities_metadata[entity_id] = attributes.copy()
        logger.debug(f"Added entity node: {entity_id}")

    def add_relationship(
        self,
        from_id: str,
        to_id: str,
        rel_type: str,
        weight: float = 1.0,
        sentiment: float = 0.0
    ) -> None:
        """Entity 간 관계 추가"""
        self.graph.add_edge(from_id, to_id,
                           relationship_type=rel_type,
                           weight=weight,
                           sentiment=sentiment)
        logger.debug(f"Added relationship: {from_id} --({rel_type})--> {to_id}")

    def get_relationships(self, entity_id: str, rel_type: Optional[str] = None) -> List[Tuple]:
        """Entity의 관계 조회"""
        relationships = []

        for successor in self.graph.successors(entity_id):
            edge_data = self.graph[entity_id][successor]
            if rel_type is None or edge_data.get('relationship_type') == rel_type:
                relationships.append((entity_id, successor, edge_data))

        return relationships

    def find_influence_path(self, source: str, target: str, max_depth: int = 5) -> List[List[str]]:
        """두 Entity 간 영향 경로 탐색"""
        try:
            paths = list(nx.all_simple_paths(self.graph, source, target, cutoff=max_depth))
            return paths
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return []

    def find_shortest_path(self, source: str, target: str) -> Optional[List[str]]:
        """최단 경로 탐색"""
        try:
            return nx.shortest_path(self.graph, source, target)
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return None

    def calculate_influence_score(self, entity_id: str) -> float:
        """Entity의 영향력 점수 계산 (PageRank)"""
        try:
            pagerank = nx.pagerank(self.graph)
            return pagerank.get(entity_id, 0.0)
        except Exception as e:
            logger.error(f"Failed to calculate influence score: {e}")
            return 0.0

    def detect_communities(self) -> List[Set[str]]:
        """커뮤니티/파벌 탐지"""
        try:
            undirected = self.graph.to_undirected()
            communities = list(nx.community.louvain_communities(undirected))
            logger.info(f"Detected {len(communities)} communities")
            return communities
        except Exception as e:
            logger.error(f"Failed to detect communities: {e}")
            return []

    def propagate_effect(
        self,
        source_entity_id: str,
        effect_strength: float = 1.0,
        decay: float = 0.8,
        max_depth: int = 5
    ) -> Dict[str, float]:
        """효과 전파 계산"""
        effects: Dict[str, float] = {source_entity_id: effect_strength}
        visited: Set[str] = set()
        queue = deque([(source_entity_id, effect_strength, 0)])

        while queue:
            node, strength, depth = queue.popleft()

            if node in visited or strength < 0.01 or depth >= max_depth:
                continue

            visited.add(node)

            for successor in self.graph.successors(node):
                edge_data = self.graph[node][successor]
                edge_weight = edge_data.get('weight', 1.0)

                propagated = strength * edge_weight * decay

                if propagated > effects.get(successor, 0):
                    effects[successor] = propagated
                    queue.append((successor, propagated, depth + 1))

        return effects

    def get_neighborhood(self, entity_id: str, depth: int = 1) -> Set[str]:
        """Entity의 근처 노드 조회"""
        neighborhood = set()

        current_level = {entity_id}
        for _ in range(depth):
            next_level = set()
            for node in current_level:
                next_level.update(self.graph.successors(node))
                next_level.update(self.graph.predecessors(node))
            neighborhood.update(next_level)
            current_level = next_level

        return neighborhood

    def remove_entity(self, entity_id: str) -> None:
        """Entity 제거"""
        if entity_id in self.graph:
            self.graph.remove_node(entity_id)
            if entity_id in self.entities_metadata:
                del self.entities_metadata[entity_id]
            logger.debug(f"Removed entity: {entity_id}")

    def get_graph_stats(self) -> Dict:
        """그래프 통계"""
        return {
            'node_count': self.graph.number_of_nodes(),
            'edge_count': self.graph.number_of_edges(),
            'density': nx.density(self.graph),
            'number_of_connected_components': nx.number_weakly_connected_components(self.graph)
        }

    def to_dict(self) -> Dict:
        """그래프를 딕셔너리로 변환"""
        return {
            'nodes': [
                {
                    'id': node,
                    'attributes': self.entities_metadata.get(node, {})
                }
                for node in self.graph.nodes()
            ],
            'edges': [
                {
                    'from': source,
                    'to': target,
                    'data': data
                }
                for source, target, data in self.graph.edges(data=True)
            ]
        }


class CausalGraphManager:
    """인과 그래프 관리"""

    def __init__(self):
        self.graph = nx.DiGraph()
        self.discovered_edges: List[Dict] = []
        self.current_turn = 0

    def add_node(self, node_id: str, node_type: str, timestamp: int, data: Dict) -> None:
        """인과 노드 추가"""
        self.graph.add_node(node_id,
                           node_type=node_type,
                           timestamp=timestamp,
                           data=data)

    def add_edge(self, from_id: str, to_id: str, relationship: str,
                weight: float = 0.5, confidence: float = 0.5,
                conditions: Optional[List[str]] = None) -> str:
        """인과 관계 추가"""
        edge_id = f"{from_id}_{to_id}"

        self.graph.add_edge(from_id, to_id,
                           relationship=relationship,
                           weight=weight,
                           confidence=confidence,
                           conditions=conditions or [],
                           discovered_at_turn=self.current_turn)

        self.discovered_edges.append({
            'edge_id': edge_id,
            'from': from_id,
            'to': to_id,
            'relationship': relationship,
            'discovered_at_turn': self.current_turn
        })

        logger.debug(f"Added causal edge: {from_id} --({relationship})--> {to_id}")
        return edge_id

    def remove_edge(self, from_id: str, to_id: str) -> None:
        """인과 관계 제거"""
        if self.graph.has_edge(from_id, to_id):
            self.graph.remove_edge(from_id, to_id)
            logger.debug(f"Removed causal edge: {from_id} --> {to_id}")

    def update_edge_weight(self, from_id: str, to_id: str, new_weight: float) -> None:
        """인과 관계 가중치 업데이트"""
        if self.graph.has_edge(from_id, to_id):
            self.graph[from_id][to_id]['weight'] = new_weight

    def propagate_causality(
        self,
        source_node_id: str,
        effect_magnitude: float = 1.0,
        decay: float = 0.8,
        max_depth: int = 5
    ) -> Dict[str, float]:
        """인과 효과 전파"""
        effects: Dict[str, float] = {source_node_id: effect_magnitude}
        visited: Set[str] = set()
        queue = deque([(source_node_id, effect_magnitude, 0)])

        while queue:
            node, magnitude, depth = queue.popleft()

            if node in visited or magnitude < 0.01 or depth >= max_depth:
                continue

            visited.add(node)

            for successor in self.graph.successors(node):
                edge_data = self.graph[node][successor]
                edge_weight = edge_data.get('weight', 1.0)

                propagated = magnitude * edge_weight * decay

                if propagated > effects.get(successor, 0):
                    effects[successor] = propagated
                    queue.append((successor, propagated, depth + 1))

        return effects

    def find_causal_paths(self, source: str, target: str) -> List[List[str]]:
        """인과 경로 탐색"""
        try:
            return list(nx.all_simple_paths(self.graph, source, target, cutoff=10))
        except (nx.NetworkXNoPath, nx.NodeNotFound):
            return []

    def detect_causal_cycles(self) -> List[List[str]]:
        """인과 사이클 감지"""
        try:
            cycles = nx.simple_cycles(self.graph)
            return list(cycles)
        except:
            return []

    def counterfactual_analysis(self, removed_node_id: str) -> Dict[str, float]:
        """반사실적 분석"""
        # 노드 제거 후 가중치 계산
        original_impacts = {}

        for node in self.graph.nodes():
            if node != removed_node_id:
                impacts = self.propagate_causality(node)
                original_impacts[node] = len(impacts)

        # 노드 임시 제거
        original_edges = list(self.graph.edges(removed_node_id))
        self.graph.remove_node(removed_node_id)

        counterfactual_impacts = {}
        for node in self.graph.nodes():
            impacts = self.propagate_causality(node)
            counterfactual_impacts[node] = len(impacts)

        # 노드 복원
        self.graph.add_node(removed_node_id)
        for from_node, to_node in original_edges:
            edge_data = self.graph.get_edge_data(from_node, to_node) or {}
            self.graph.add_edge(from_node, to_node, **edge_data)

        # 영향도 차이 계산
        impact_diff = {}
        for node in original_impacts:
            diff = original_impacts[node] - counterfactual_impacts.get(node, 0)
            if diff > 0:
                impact_diff[node] = diff

        return impact_diff

    def to_dict(self) -> Dict:
        """그래프를 딕셔너리로 변환"""
        return {
            'nodes': [
                {
                    'id': node,
                    'type': data.get('node_type'),
                    'timestamp': data.get('timestamp'),
                    'data': data.get('data', {})
                }
                for node, data in self.graph.nodes(data=True)
            ],
            'edges': [
                {
                    'from': source,
                    'to': target,
                    'relationship': data.get('relationship'),
                    'weight': data.get('weight'),
                    'confidence': data.get('confidence')
                }
                for source, target, data in self.graph.edges(data=True)
            ]
        }


class GenealogyManager:
    """가계도 관리"""

    def __init__(self):
        self.family_tree = nx.DiGraph()
        self.marriages: Dict[Tuple[str, str], int] = {}  # (id1, id2) -> year

    def add_person(self, person_id: str, birth_year: int, death_year: Optional[int] = None) -> None:
        """사람 추가"""
        self.family_tree.add_node(person_id,
                                 birth_year=birth_year,
                                 death_year=death_year)

    def add_parent_child(self, parent_id: str, child_id: str) -> None:
        """부모-자식 관계 추가"""
        self.family_tree.add_edge(parent_id, child_id, relationship='parent_of')

    def add_marriage(self, person1_id: str, person2_id: str, year: int) -> None:
        """결혼 관계 추가"""
        # 양방향
        self.family_tree.add_edge(person1_id, person2_id, relationship='spouse', year=year)
        self.family_tree.add_edge(person2_id, person1_id, relationship='spouse', year=year)

        # 정렬된 튜플로 저장
        key = tuple(sorted([person1_id, person2_id]))
        self.marriages[key] = year

    def get_ancestors(self, person_id: str, generations: int = 5) -> List[Tuple[str, int]]:
        """직계 조상 추적"""
        ancestors = []
        current_gen = [person_id]

        for gen in range(generations):
            next_gen = []

            for person in current_gen:
                # 부모 찾기
                parents = [
                    n for n in self.family_tree.predecessors(person)
                    if self.family_tree[n][person].get('relationship') == 'parent_of'
                ]

                for parent in parents:
                    ancestors.append((parent, gen + 1))
                    next_gen.append(parent)

            current_gen = next_gen

            if not current_gen:
                break

        return ancestors

    def get_descendants(self, person_id: str, generations: int = 5) -> List[Tuple[str, int]]:
        """직계 후손 추적"""
        descendants = []
        current_gen = [person_id]

        for gen in range(generations):
            next_gen = []

            for person in current_gen:
                # 자식 찾기
                children = [
                    n for n in self.family_tree.successors(person)
                    if self.family_tree[person][n].get('relationship') == 'parent_of'
                ]

                for child in children:
                    descendants.append((child, gen + 1))
                    next_gen.append(child)

            current_gen = next_gen

            if not current_gen:
                break

        return descendants

    def find_common_ancestor(self, person1_id: str, person2_id: str) -> Optional[str]:
        """공통 조상 찾기"""
        ancestors1 = set(a[0] for a in self.get_ancestors(person1_id, 10))
        ancestors2 = set(a[0] for a in self.get_ancestors(person2_id, 10))

        common = ancestors1 & ancestors2

        if common:
            # 가장 최근의 공통 조상 반환
            closest = min(common, key=lambda x:
                         max(self._generation_distance(person1_id, x),
                             self._generation_distance(person2_id, x)))
            return closest

        return None

    def _generation_distance(self, person_id: str, ancestor_id: str) -> int:
        """인물과 조상 간의 세대 거리"""
        paths = list(nx.all_simple_paths(self.family_tree, ancestor_id, person_id))
        if paths:
            return len(paths[0]) - 1
        return float('inf')

    def get_siblings(self, person_id: str) -> List[str]:
        """형제자매 조회"""
        # 공통 부모를 가진 사람들
        parents = [
            n for n in self.family_tree.predecessors(person_id)
            if self.family_tree[n][person_id].get('relationship') == 'parent_of'
        ]

        siblings = set()
        for parent in parents:
            children = [
                n for n in self.family_tree.successors(parent)
                if self.family_tree[parent][n].get('relationship') == 'parent_of'
            ]
            siblings.update(children)

        siblings.discard(person_id)
        return list(siblings)

    def get_spouse(self, person_id: str) -> Optional[str]:
        """배우자 조회"""
        for successor in self.family_tree.successors(person_id):
            if self.family_tree[person_id][successor].get('relationship') == 'spouse':
                return successor

        return None

    def get_generation_size(self, person_id: str, generation: int) -> int:
        """특정 세대의 크기"""
        if generation == 0:
            return 1

        if generation > 0:
            # 후손
            descendants = self.get_descendants(person_id, generation)
            return len(set(d[0] for d in descendants if d[1] == generation))
        else:
            # 조상
            ancestors = self.get_ancestors(person_id, abs(generation))
            return len(set(a[0] for a in ancestors if a[1] == abs(generation)))

    def to_dict(self) -> Dict:
        """가계도를 딕셔너리로 변환"""
        return {
            'people': [
                {
                    'id': node,
                    'birth_year': data.get('birth_year'),
                    'death_year': data.get('death_year')
                }
                for node, data in self.family_tree.nodes(data=True)
            ],
            'relationships': [
                {
                    'from': source,
                    'to': target,
                    'type': data.get('relationship'),
                    'year': data.get('year')
                }
                for source, target, data in self.family_tree.edges(data=True)
            ]
        }
