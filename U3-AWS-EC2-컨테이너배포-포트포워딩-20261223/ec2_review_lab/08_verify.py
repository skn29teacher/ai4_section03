import asyncio
from runtime import running
from tunnel import tunnel

cases = [
    ("즉시 승인", {"review": "배송 지연", "draft": "죄송합니다. 고객센터로 문의 주세요."}, 200, "approved", 1),
    ("재작성", {"review": "파손", "draft": "무조건 환불"}, 200, "approved", 2),
    ("이관", {"review": "결제 오류", "draft": "문의"}, 200, "escalated", 1),
    ("입력 오류", {"review": "배송 지연", "draft": ""}, 422, None, None),
]


async def main():
    with running() as direct:
        async with tunnel() as remote:
            for name, payload, code, status, count in cases:
                a = direct.post("/review", json=payload)
                b = await remote.post("/review", json=payload)
                assert a.status_code == b.status_code == code and a.json() == b.json()
                result = b.json()
                assert (result.get("status"), result.get("attempt")) == (status, count)
                if code == 422:
                    assert result["detail"][0]["loc"][-1] == "draft"
                print("PASS", name, code, status or "draft")
    print("4/4 일치 · 터널과 컨테이너 종료")


if __name__ == "__main__":
    asyncio.run(main())
