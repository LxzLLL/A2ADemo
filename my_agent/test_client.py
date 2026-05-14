import httpx

from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers import new_text_message
from a2a.types.a2a_pb2 import Role, SendMessageRequest


async def main() -> None:
    base_url = 'http://127.0.0.1:9999'

    async with httpx.AsyncClient() as httpx_client:
        resolver = A2ACardResolver(
            httpx_client=httpx_client,
            base_url=base_url,
        )

        print(f'Fetching agent card from: {base_url}')
        agent_card = await resolver.get_agent_card()
        print(f'Agent: {agent_card.name}')
        print(f'Description: {agent_card.description}')

        print('\n--- Send Message ---')
        config = ClientConfig(streaming=False)
        client = await create_client(agent=agent_card, client_config=config)

        message = new_text_message('2 + 3', role=Role.ROLE_USER)
        request = SendMessageRequest(message=message)

        print('Sending: 2 + 3')
        async for chunk in client.send_message(request):
            print('Response:', chunk)

        await client.close()


if __name__ == '__main__':
    import asyncio
    asyncio.run(main())
