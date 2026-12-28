"""Docker 안에서 실행하는 예매 서버. Dockerfile의 CMD가 이 파일을 실행한다."""
import json
import os
import time
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import psycopg

NAME = os.environ["ROLE"]
SEATS = [str(n) for n in range(1, 11)]
ZONES = [f"{letter}{number}" for letter in "ABCD" for number in range(1, 11)]


def connect():
    return psycopg.connect(
        host=os.environ["PGHOST"],
        port=int(os.environ.get("PGPORT", "5432")),
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
        connect_timeout=3,
        application_name=NAME,
    )


def init_schema():
    for _ in range(30):
        try:
            with closing(connect()) as db:
                with db.cursor() as cur:
                    cur.execute("""CREATE TABLE IF NOT EXISTS tickets(
                        id BIGSERIAL PRIMARY KEY,
                        zone TEXT NOT NULL,
                        seat INTEGER NOT NULL,
                        seller TEXT NOT NULL,
                        UNIQUE(zone, seat))""")
                db.commit()
            return
        except psycopg.Error:
            time.sleep(.2)
    raise RuntimeError("PostgreSQL에 연결할 수 없습니다.")

class Ticket(BaseHTTPRequestHandler):
    def send(self, code, body):
        data = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass  # 상태 확인이 반복되어도 예매 로그는 읽을 수 있게 한다.

    def do_GET(self):
        if self.path != "/health":
            return self.send(404, {})
        with closing(connect()) as db:
            with db.cursor() as cur:
                cur.execute("SELECT zone,seat,id,seller FROM tickets ORDER BY id")
                rows = cur.fetchall()
        self.send(200, {"role": NAME, "sold": rows})

    def do_POST(self):
        if self.headers.get("X-Key") != os.environ["LAB_KEY"]:
            return self.send(403, {})
        parts = self.path.split("/")
        if len(parts) != 4 or parts[1] != "book" or parts[2] not in ZONES or parts[3] not in SEATS:
            return self.send(400, {})
        zone, seat = parts[2], int(parts[3])
        try:
            with closing(connect()) as db:
                with db.cursor() as cur:
                    cur.execute(
                        "INSERT INTO tickets(zone,seat,seller) VALUES (%s,%s,%s)"
                        " ON CONFLICT (zone,seat) DO NOTHING RETURNING id",
                        (zone, seat, NAME),
                    )
                    row = cur.fetchone()
                db.commit()
            if row is None:
                print("ALREADY SOLD", zone, seat, flush=True)
                return self.send(409, {"role": NAME})
            number = row[0]
            print("SOLD", NAME, zone, seat, "ticket", number, flush=True)
            self.send(201, {"id": number, "role": NAME})
        except psycopg.Error as exc:
            print("DB ERROR", str(exc), flush=True)
            self.send(503, {"role": NAME})

if __name__ == "__main__":
    init_schema()
    ThreadingHTTPServer(("0.0.0.0", 8000), Ticket).serve_forever()
