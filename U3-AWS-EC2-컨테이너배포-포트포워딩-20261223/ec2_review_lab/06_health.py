from runtime import running

with running() as api:
    health = api.get("/health")
    print(health.status_code, health.json())
    response = api.post("/review", json={"review": "상품 파손", "draft": "무조건 환불"})
    data = response.json()
    print(response.status_code, data["status"], data["attempt"], data["issues"])
    assert health.json()["ok"] and response.status_code == 200
    assert data["status"] == "approved" and data["attempt"] == 2
