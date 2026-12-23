from runtime import running

with running() as api:
    missing = api.get("/missing")
    invalid = api.post("/review", json={"review": "배송 지연", "draft": " "})
    print("경로", missing.status_code)
    print("입력", invalid.status_code, invalid.json()["detail"][0]["loc"])
    assert (missing.status_code, invalid.status_code) == (404, 422)
    assert invalid.json()["detail"][0]["loc"][-1] == "draft"
