import uvicorn
from starlette.applications import Starlette

from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import (
    create_agent_card_routes,
    create_jsonrpc_routes,
)
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentInterface,
    AgentSkill,
)
from agent_executor import (
    CalculatorAgentExecutor,
)


if __name__ == '__main__':
    
    calculator_skill = AgentSkill(
        id='calculator',
        name='数学计算器',
        description='一个可以执行基本数学运算的计算器技能，支持加法、减法、乘法和除法。',
        tags=['math', 'arithmetic', 'calculator'],
        examples=[
            'What is 2 + 2?',
            'Calculate 5 * 3',
            'What is the result of 10 / 2?',
            'Subtract 4 from 9',
        ],
    )
    
    agent_card = AgentCard(
        name='Calculator Agent',
        description='A simple agent that can perform basic arithmetic calculations.',
        version='0.1.0',
        default_input_modes=['text/plain'],
        default_output_modes=['text/plain'],
        capabilities=AgentCapabilities(
            streaming=False, extended_agent_card=False
        ),
        supported_interfaces=[
            AgentInterface(
                protocol_binding='JSONRPC',
                url='http://127.0.0.1:9999'
            )
        ], 
        skills=[calculator_skill],
    )
    
    request_handler = DefaultRequestHandler(
        agent_card=agent_card,
        agent_executor=CalculatorAgentExecutor(),
        task_store=InMemoryTaskStore(),
    )

    routes = []
    routes.extend(create_agent_card_routes(agent_card))
    routes.extend(create_jsonrpc_routes(request_handler, '/'))

    app = Starlette(routes=routes)

    uvicorn.run(app, host='127.0.0.1', port=9999)
