import re
from a2a.helpers import (
    new_task_from_user_message,
    new_text_artifact,
    new_text_message,
)
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.types.a2a_pb2 import (
    TaskArtifactUpdateEvent,
    TaskState,
    TaskStatus,
    TaskStatusUpdateEvent,
)


class CalculatorAgent:
    """Calculator Agent - 执行基本数学运算"""

    PATTERN = re.compile(
        r'^(.+?)\s*([+\-*/])\s*(.+?)$'
    )

    def invoke(self, expression: str) -> str:
        """解析并计算数学表达式"""
        expression = expression.strip()

        # 尝试匹配 "A op B" 格式
        match = self.PATTERN.match(expression)
        if match:
            left, op, right = match.groups()
            try:
                a = float(left.strip())
                b = float(right.strip())
            except ValueError:
                return f"错误: 无法解析数字 '{left.strip()}' 或 '{right.strip()}'"

            if op == '+':
                result = a + b
            elif op == '-':
                result = a - b
            elif op == '*':
                result = a * b
            elif op == '/':
                if b == 0:
                    return "错误: 除数不能为0"
                result = a / b
            else:
                return f"错误: 不支持的运算符 '{op}'"

            # 整数显示为整数
            if result == int(result):
                return f"{int(result)}"
            return f"{result}"

        # 尝试直接 eval 作为后备（仅用于简单场景）
        try:
            # 安全检查：只允许数字和运算符
            if re.match(r'^[\d\s+\-*/().]+$', expression):
                result = eval(expression)
                if result == int(result):
                    return str(int(result))
                return str(result)
            else:
                return "错误: 请使用格式 '数字 运算符 数字'，例如 '2 + 3'"
        except Exception as e:
            return f"错误: {str(e)}"


class CalculatorAgentExecutor(AgentExecutor):
    """计算器Agent执行器"""

    def __init__(self) -> None:
        self.agent = CalculatorAgent()

    async def execute(
        self,
        context: RequestContext,
        event_queue: EventQueue,
    ) -> None:
        """执行计算并返回结果"""
        task = context.current_task or new_task_from_user_message(
            context.message
        )
        await event_queue.enqueue_event(task)

        await event_queue.enqueue_event(
            TaskStatusUpdateEvent(
                task_id=context.task_id,
                context_id=context.context_id,
                status=TaskStatus(
                    state=TaskState.TASK_STATE_WORKING,
                    message=new_text_message('正在计算...'),
                ),
            )
        )

        # 从用户消息中提取表达式
        user_input = context.message.parts[0].text if context.message.parts else ""
        result = self.agent.invoke(user_input)

        await event_queue.enqueue_event(
            TaskArtifactUpdateEvent(
                task_id=context.task_id,
                context_id=context.context_id,
                artifact=new_text_artifact(name='calculation_result', text=result),
            )
        )
        await event_queue.enqueue_event(
            TaskStatusUpdateEvent(
                task_id=context.task_id,
                context_id=context.context_id,
                status=TaskStatus(state=TaskState.TASK_STATE_COMPLETED),
            )
        )

    async def cancel(
        self, context: RequestContext, event_queue: EventQueue
    ) -> None:
        """取消不支持"""
        raise Exception('cancel not supported')  # noqa: ARG001, ARG002