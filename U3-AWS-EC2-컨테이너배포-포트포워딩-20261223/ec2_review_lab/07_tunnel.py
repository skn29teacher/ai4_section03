import asyncio
from runtime import running
from tunnel import tunnel


async def main():
    with running() as direct:
        expected = direct.get("/health").json()
        async with tunnel(18551) as remote:
            response = await remote.get("/health")
            assert response.status_code == 200 and response.json() == expected
            print("SSH 18551 -> 18550 -> 8000", response.status_code, response.json())


if __name__ == "__main__":
    asyncio.run(main())
