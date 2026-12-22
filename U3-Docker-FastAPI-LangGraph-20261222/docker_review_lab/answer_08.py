from fastapi.testclient import TestClient
from local_checks import app, check, READY
from serve import running

extra = ("내용 확인 필요", {"review": "결제 오류", "draft": READY}, 200, "escalated", 1)
with TestClient(app) as local:
    expected = check(local, extra)
assert expected[1]["issues"] == ["담당자 확인"]

for n in (1, 2):
    with running() as remote:
        actual = check(remote, extra)
        assert actual == expected
        print(n, actual[0], actual[1]["status"], actual[1]["issues"], "일치")
