"""
Protagonist Narrator
주인공의 생애사를 체계적으로 정리하고 서술하는 모듈
"""

import logging
import json
from typing import Dict, Any, List, Optional
from pathlib import Path
from dataclasses import asdict

logger = logging.getLogger(__name__)


class ProtagonistNarrator:
    """주인공의 생애사를 정리하고 출력"""

    def __init__(self, protagonist: 'Entity', config: Dict[str, Any]):
        self.protagonist = protagonist
        self.config = config

    def generate_narrative(self) -> str:
        """주인공의 생애사 내러티브 생성"""
        narrative = []

        # 제목
        narrative.append("=" * 100)
        narrative.append(f"【 {self.protagonist.name}의 생애사 】".center(100))
        narrative.append("=" * 100)

        # 기본 정보
        narrative.append("\n【 기본 정보 】")
        narrative.append(f"이름 (Name):        {self.protagonist.name}")
        narrative.append(f"출생연도:           {self.protagonist.birth_year}")
        narrative.append(f"성별 (Gender):      {'남성' if self.protagonist.gender == 'male' else '여성'}")
        narrative.append(f"중요도 (Rank):      {self._get_importance_label()}")
        narrative.append(f"민족:               {self.protagonist.ethnicity}")
        narrative.append(f"배경:               {self.config.get('protagonist_background', 'Unknown')}")

        # 성격 & 가치관
        narrative.append("\n【 성격 & 가치관 】")
        narrative.append(f"성격 특성 (Traits): {', '.join(self.protagonist.personality.traits)}")
        narrative.append(f"가치관 (Values):    {', '.join(self.protagonist.personality.values)}")
        narrative.append(f"공포 (Fears):       {', '.join(self.protagonist.personality.fears)}")
        narrative.append(f"욕망 (Desires):     {', '.join(self.protagonist.personality.desires)}")

        # 생애 상태 변화
        narrative.append("\n【 생애 상태 변화 】")
        state_history = self._get_state_history()

        if state_history:
            for turn, state in state_history.items():
                year = self._calculate_year(turn)
                narrative.append(f"\n{year}년 (Turn {turn}):")
                narrative.append(f"  • 건강:         {state.get('health', 0):.2f}")
                narrative.append(f"  • 재산:         {state.get('wealth', 0):.2f}")
                narrative.append(f"  • 사회적 지위: {state.get('social_status', 0):.2f}")
                narrative.append(f"  • 직업:         {state.get('occupation', '없음')}")
                narrative.append(f"  • 감정 상태:   {state.get('emotional_state', '중립')}")

            # 변화 요약
            first_state = state_history.get(0, {})
            last_turn = max(state_history.keys())
            last_state = state_history.get(last_turn, {})

            narrative.append(f"\n【 변화 요약 】")
            health_change = last_state.get('health', 0) - first_state.get('health', 0)
            wealth_change = last_state.get('wealth', 0) - first_state.get('wealth', 0)
            status_change = last_state.get('social_status', 0) - first_state.get('social_status', 0)

            narrative.append(f"건강 변화:     {health_change:+.2f}")
            narrative.append(f"재산 변화:     {wealth_change:+.2f}")
            narrative.append(f"지위 변화:     {status_change:+.2f}")

        # 생애 이벤트
        if self.protagonist.life_events:
            narrative.append(f"\n【 생애 이벤트 】 ({len(self.protagonist.life_events)}개)")
            for i, event in enumerate(self.protagonist.life_events, 1):
                narrative.append(f"  {i}. {event}")
        else:
            narrative.append("\n【 생애 이벤트 】")
            narrative.append("  (아직 기록된 이벤트가 없습니다)")

        # 관계 정보
        narrative.append(f"\n【 주요 관계 】")
        if self.protagonist.relationships:
            for related_id, relationship in list(self.protagonist.relationships.items())[:5]:
                rel_type = relationship.relationship_type if hasattr(relationship, 'relationship_type') else '알려지지 않음'
                narrative.append(f"  • {related_id}: {rel_type}")
        else:
            narrative.append("  • 기록된 주요 관계 없음")

        narrative.append("\n" + "=" * 100)

        return "\n".join(narrative)

    def save_narrative(self, output_dir: Path) -> str:
        """생애사를 파일로 저장"""
        narrative = self.generate_narrative()

        output_dir.mkdir(parents=True, exist_ok=True)

        # 텍스트 파일로 저장
        txt_file = output_dir / f"{self.protagonist.name}_narrative.txt"
        with open(txt_file, 'w', encoding='utf-8') as f:
            f.write(narrative)

        logger.info(f"Saved protagonist narrative to {txt_file}")

        # JSON으로도 저장 (구조화된 데이터)
        json_data = {
            'name': self.protagonist.name,
            'birth_year': self.protagonist.birth_year,
            'gender': self.protagonist.gender,
            'importance': self.protagonist.importance.value,
            'background': self.config.get('protagonist_background', ''),
            'personality': asdict(self.protagonist.personality),
            'state_history': self._get_state_history(),
            'life_events': self.protagonist.life_events,
            'relationships_count': len(self.protagonist.relationships)
        }

        json_file = output_dir / f"{self.protagonist.name}_narrative.json"
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)

        logger.info(f"Saved protagonist data to {json_file}")

        return str(txt_file)

    def _get_importance_label(self) -> str:
        """중요도를 한글로 표현"""
        importance_labels = {
            'S': 'S급 (최고 지도층)',
            'A': 'A급 (중요 인물)',
            'B': 'B급 (일반 인물)',
            'C': 'C급 (배경 인물)'
        }
        return importance_labels.get(self.protagonist.importance.value, '미정')

    def _get_state_history(self) -> Dict[int, Dict[str, Any]]:
        """상태 히스토리를 정렬된 딕셔너리로 반환"""
        result = {}
        for turn, state in self.protagonist.state_history.items():
            if isinstance(turn, int):
                # Entity State 객체면 asdict로 변환
                if hasattr(state, '__dict__'):
                    result[turn] = asdict(state)
                else:
                    result[turn] = state
        return dict(sorted(result.items()))

    def _calculate_year(self, turn: int) -> int:
        """Turn 번호로부터 연도 계산"""
        turns_per_year = self.config.get('turns_per_year', 4)
        start_year = self.config.get('start_year', 1900)
        year_offset = turn // turns_per_year
        return start_year + year_offset

    def generate_summary(self) -> str:
        """한 문단 요약"""
        state_history = self._get_state_history()

        summary_parts = [
            f"{self.protagonist.name}는 {self.protagonist.birth_year}년생 {self._get_importance_label()}의 인물로,"
        ]

        if state_history:
            first_state = state_history.get(0, {})
            summary_parts.append(
                f"처음에는 건강도 {first_state.get('health', 0):.1f}, 재산도 {first_state.get('wealth', 0):.1f}였던 인물이다."
            )

        if self.protagonist.life_events:
            summary_parts.append(
                f"생애 동안 {len(self.protagonist.life_events)}가지의 중요한 사건을 경험했다."
            )

        personality_traits = ', '.join(self.protagonist.personality.traits[:2])
        summary_parts.append(f"성격상 {personality_traits}한 특징을 보인다.")

        return " ".join(summary_parts)
