import asyncio
from runtime import running
from tunnel import tunnel


async def main():
    payload = {"review": "배송 지연", "draft": "확인 중", "limit": 1}
    with running() as direct:
        expected = direct.post("/review", json=payload)
        async with tunnel(18552) as remote:
            response = await remote.post("/review", json=payload)
            assert response.status_code == expected.status_code == 200
            assert response.json() == expected.json()
            data = response.json()
            assert data["status"] == "escalated"
            print("입구 18552", response.status_code, data["status"], data["issues"])


if __name__ == "__main__":
    asyncio.run(main())
