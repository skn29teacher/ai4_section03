"""공연장 기념품 수령대. 교안에서 쓰는 Docker 컨테이너 한 개에 프로세스 한 개를 띄운다."""
import os
import re
import signal
from uuid import uuid4

import psycopg
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI()
BOOT = uuid4().hex[:8]


class Pickup(BaseModel):
    ticket: str


def query(sql, args=()):
    # PostgreSQL 주소와 계정은 compose.yaml의 PG 환경 변수에서 읽는다.
    try:
        with psycopg.connect(connect_timeout=2, options="-c statement_timeout=1500") as conn:
            return conn.execute(sql, args).fetchall()
    except psycopg.Error as error:
        print("DB ERROR", type(error).__name__, flush=True)
        raise HTTPException(503, "수령 내역을 읽을 수 없습니다.") from error


@app.get("/")
def home():
    return FileResponse("index.html")


@app.get("/live")
def live():
    return {"boot": BOOT}


@app.get("/health")
def health():
    # DB 연결뿐 아니라 실제로 쓰는 표를 읽어 본다.
    count = query("SELECT count(*) FROM pickups")[0][0]
    return {"boot": BOOT, "count": count}


@app.get("/pickups")
def recent():
    rows = query("SELECT ticket, picked_at FROM pickups ORDER BY picked_at DESC LIMIT 8")
    return [{"ticket": ticket, "at": at} for ticket, at in rows]


@app.post("/pickups", status_code=201)
def pickup(order: Pickup):
    ticket = order.ticket.strip().upper()
    if not re.fullmatch("[A-Z0-9-]{1,12}", ticket):
        raise HTTPException(400, "영문, 숫자, 붙임표로 1~12자를 입력하세요.")
    rows = query(
        "INSERT INTO pickups(ticket) VALUES (%s) ON CONFLICT DO NOTHING RETURNING ticket",
        (ticket,),
    )
    if not rows:
        raise HTTPException(409, f"{ticket}은 이미 받아 간 표입니다.")
    print("PICKUP", ticket, "boot", BOOT, flush=True)
    return {"ticket": ticket, "boot": BOOT}


# 2교시 전용. 터미널에서 보낸 신호를 받으면 메인 프로세스를 즉시 끝낸다.
# 웹에서 누구나 앱을 끌 수 있는 주소는 만들지 않는다.
def panic(signum, frame):
    print("PANIC", BOOT, "exit=42", flush=True)
    os._exit(42)


if __name__ == "__main__":
    signal.signal(signal.SIGUSR1, panic)
    print("START", BOOT, "pid", os.getpid(), flush=True)
    uvicorn.run(app, host="0.0.0.0", port=8000, access_log=False)
