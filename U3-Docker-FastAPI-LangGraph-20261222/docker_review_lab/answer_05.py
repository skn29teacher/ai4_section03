from pathlib import Path

root = Path(__file__).resolve().parent
lines = (root / "Dockerfile").read_text(encoding="utf-8").splitlines()
deps = lines.index("COPY requirements.txt .")
install = next(i for i, line in enumerate(lines) if "pip install" in line)
source = lines.index("COPY review_graph.py api.py ./")
assert deps < install < source
print("줄 번호", deps + 1, install + 1, source + 1)

rules = (root / ".dockerignore").read_text(encoding="utf-8").splitlines()
assert rules[0] == "**"
for name in (".env", "answer_05.py", "api.py"):
    included = "!" + name in rules
    print(name, "포함" if included else "제외")
    assert included == (name == "api.py")
