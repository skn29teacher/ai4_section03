from serve import running

with running(port=18551) as client:
    print("호스트 18551 -> 컨테이너 8000")
    for path in ("/health", "/missing"):
        res = client.get(path)
        print(path, res.status_code)
        assert res.status_code == (200 if path == "/health" else 404)
    res = client.post("/review", json={"review": "파손", "draft": ""})
    print("/review", res.status_code)
    assert res.status_code == 422
