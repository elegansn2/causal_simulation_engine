"""
기본 Agent 인터페이스
모든 Agent는 이 베이스 클래스를 상속
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
from dataclasses import dataclass
from enum import Enum
import logging

logger = logging.getLogger(__name__)


class ExecutionMethod(Enum):
    """Agent 실행 방식"""
    LLM = "llm"
    CODE = "code"
    HYBRID = "hybrid"


@dataclass
class AgentTask:
    """Agent에게 할당되는 작업"""
    task_id: str
    task_type: str
    input: Dict[str, Any]
    context: Dict[str, Any]
    metadata: Dict[str, Any] = None


@dataclass
class ExecutionDecision:
    """Agent의 실행 방식 결정"""
    method: ExecutionMethod
    reasoning: str
    llm_prompt: Optional[str] = None
    code_snippet: Optional[str] = None


class BaseAgent(ABC):
    """모든 Agent의 베이스 클래스"""

    def __init__(self, agent_id: str, agent_name: str):
        self.agent_id = agent_id
        self.agent_name = agent_name
        self.execution_log = []
        self.stats = {
            'tasks_executed': 0,
            'tasks_failed': 0,
            'execution_time_total': 0.0
        }

    @abstractmethod
    def decide_execution_method(self, task: AgentTask) -> ExecutionDecision:
        """
        작업에 대한 실행 방식 결정
        LLM, Code, 또는 Hybrid 중 선택
        """
        pass

    @abstractmethod
    def execute(self, task: AgentTask) -> Dict[str, Any]:
        """
        작업 실행 및 결과 반환
        """
        pass

    def log_execution(self, task_id: str, method: ExecutionMethod,
                     success: bool, result: Optional[Dict] = None,
                     error: Optional[str] = None) -> None:
        """실행 로그 기록"""
        log_entry = {
            'task_id': task_id,
            'method': method.value,
            'success': success,
            'result': result,
            'error': error
        }
        self.execution_log.append(log_entry)

        if success:
            self.stats['tasks_executed'] += 1
        else:
            self.stats['tasks_failed'] += 1

    def get_stats(self) -> Dict[str, Any]:
        """Agent 통계"""
        return {
            'agent_id': self.agent_id,
            'agent_name': self.agent_name,
            **self.stats,
            'success_rate': (
                (self.stats['tasks_executed'] /
                 (self.stats['tasks_executed'] + self.stats['tasks_failed']) * 100)
                if (self.stats['tasks_executed'] + self.stats['tasks_failed']) > 0
                else 0
            )
        }


class LLMBasedAgent(BaseAgent):
    """LLM 기반 Agent의 베이스 클래스"""

    def __init__(self, agent_id: str, agent_name: str, model_name: str = "claude"):
        super().__init__(agent_id, agent_name)
        self.model_name = model_name
        self.default_temperature = 0.9
        self.default_top_p = 0.95

    def decide_execution_method(self, task: AgentTask) -> ExecutionDecision:
        """LLM Agent는 항상 LLM 사용"""
        return ExecutionDecision(
            method=ExecutionMethod.LLM,
            reasoning="LLM-based agent: always use LLM for creative generation"
        )

    def build_prompt(self, task: AgentTask) -> str:
        """작업에 맞는 프롬프트 구성"""
        base_prompt = self._get_base_prompt()
        context = self._format_context(task.context)
        input_data = self._format_input(task.input)

        return f"""{base_prompt}

[Context]
{context}

[Input]
{input_data}

[Requirements]
{self._get_requirements()}

Proceed with the task."""

    def _get_base_prompt(self) -> str:
        """에이전트별 기본 프롬프트"""
        return "You are a creative AI assistant."

    def _format_context(self, context: Dict[str, Any]) -> str:
        """컨텍스트 포매팅"""
        lines = []
        for key, value in context.items():
            if isinstance(value, dict):
                lines.append(f"{key}:")
                for k, v in value.items():
                    lines.append(f"  {k}: {v}")
            else:
                lines.append(f"{key}: {value}")
        return "\n".join(lines)

    def _format_input(self, input_data: Dict[str, Any]) -> str:
        """입력 데이터 포매팅"""
        lines = []
        for key, value in input_data.items():
            lines.append(f"{key}: {value}")
        return "\n".join(lines)

    def _get_requirements(self) -> str:
        """작업 요구사항"""
        return """
1. Generate creative and unpredictable results
2. Avoid generic or typical outcomes
3. Create meaningful connections and implications
4. Consider multiple perspectives and possibilities"""


class CodeBasedAgent(BaseAgent):
    """코드 기반 Agent의 베이스 클래스"""

    def __init__(self, agent_id: str, agent_name: str):
        super().__init__(agent_id, agent_name)
        self.generated_code_history = []

    def decide_execution_method(self, task: AgentTask) -> ExecutionDecision:
        """Code Agent는 항상 코드 사용"""
        return ExecutionDecision(
            method=ExecutionMethod.CODE,
            reasoning="Code-based agent: always use code for computation"
        )

    def should_execute_code(self, task: AgentTask) -> bool:
        """코드 실행이 필요한지 판단"""
        task_type = task.task_type.lower()

        code_suitable_tasks = [
            'calculation', 'processing', 'optimization',
            'data_management', 'graph_operation', 'file_io',
            'probability_computation'
        ]

        return any(suitable in task_type for suitable in code_suitable_tasks)

    def execute(self, task: AgentTask) -> Dict[str, Any]:
        """코드 실행"""
        try:
            result = self.execute_code(task)
            self.log_execution(task.task_id, ExecutionMethod.CODE, True, result)
            return result
        except Exception as e:
            logger.error(f"Code execution failed: {e}")
            self.log_execution(task.task_id, ExecutionMethod.CODE, False, error=str(e))
            return {'error': str(e)}

    @abstractmethod
    def execute_code(self, task: AgentTask) -> Dict[str, Any]:
        """실제 코드 실행 로직"""
        pass


class HybridAgent(BaseAgent):
    """하이브리드 Agent의 베이스 클래스"""

    def __init__(self, agent_id: str, agent_name: str):
        super().__init__(agent_id, agent_name)
        self.code_threshold = 0.5  # 코드 사용 확률 임계값

    def decide_execution_method(self, task: AgentTask) -> ExecutionDecision:
        """작업 특성에 따라 LLM/Code/Hybrid 결정"""
        complexity = task.input.get('complexity', 0.5)
        requires_calculation = task.input.get('requires_calculation', False)
        requires_creativity = task.input.get('requires_creativity', False)

        if requires_calculation and not requires_creativity:
            return ExecutionDecision(
                method=ExecutionMethod.CODE,
                reasoning="High calculation requirement, low creativity need"
            )
        elif requires_creativity and not requires_calculation:
            return ExecutionDecision(
                method=ExecutionMethod.LLM,
                reasoning="High creativity requirement, low calculation need"
            )
        else:
            return ExecutionDecision(
                method=ExecutionMethod.HYBRID,
                reasoning="Mixed requirements: use both LLM and Code"
            )

    @abstractmethod
    def execute(self, task: AgentTask) -> Dict[str, Any]:
        """하이브리드 실행"""
        pass
