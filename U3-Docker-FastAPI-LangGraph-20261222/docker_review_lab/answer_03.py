from fastapi.testclient import TestClient
from api import app

with TestClient(app) as client:
    for field, bad in [("limit", 0), ("limit", "2"), ("review", "  "), ("debug", True)]:
        body = {"review": "배송 지연", "draft": "확인 중", field: bad}
        response = client.post("/review", json=body)
        assert response.status_code == 422
        error = response.json()["detail"][0]
        assert error["loc"][-1] == field
        print(field, repr(bad), response.status_code, error["type"])
