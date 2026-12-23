import subprocess
import time
from contextlib import contextmanager
import httpx

HOST = "127.0.0.1"
SERVER_PORT = 18550
DIRECT = f"http://{HOST}:{SERVER_PORT}"


@contextmanager
def running():
    args = ["docker", "run", "--rm", "-d", "--label", "lab=day51-review",
            "-p", f"{HOST}:{SERVER_PORT}:8000", "day51-review:1.0"]
    cid = subprocess.check_output(args, encoding="utf-8").strip()
    try:
        with httpx.Client(base_url=DIRECT, timeout=3, trust_env=False) as api:
            for _ in range(60):
                try:
                    res = api.get("/health")
                    if res.status_code == 200 and res.json().get("service") == "day50-review":
                        break
                except httpx.TransportError:
                    pass
                time.sleep(0.5)
            else:
                raise RuntimeError("API 준비 실패")
            yield api
    finally:
        subprocess.run(["docker", "stop", "-t", "5", cid], check=True, stdout=subprocess.DEVNULL)
