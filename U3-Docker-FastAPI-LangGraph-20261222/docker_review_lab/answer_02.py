from review_graph import run_review

for review in ("배송 지연", "결제 오류"):
    result = run_review(review, "확인 중입니다.", limit=3)
    print(review, result["status"], result["attempt"], result["issues"])
    if review == "배송 지연":
        assert result["status"] == "approved" and result["attempt"] == 2
    else:
        assert result["status"] == "escalated" and result["attempt"] == 1
        assert "담당자 확인" in result["issues"]
