from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field
from review_graph import run_review

app = FastAPI(title="Day 50 Review API")


class Request(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    review: str = Field(min_length=1, max_length=500)
    draft: str = Field(min_length=1, max_length=500)
    limit: int = Field(default=2, ge=1, le=3, strict=True)


@app.get("/health")
def health():
    return {"service": "day50-review", "ok": True}


@app.post("/review")
def review(body: Request):
    return run_review(body.review, body.draft, body.limit)


if __name__ == "__main__":
    from fastapi.testclient import TestClient

    with TestClient(app) as client:
        print(client.get("/health").json())
        response = client.post("/review", json={"review": "배송 지연", "draft": "확인 중입니다."})
        print(response.status_code, response.json())
