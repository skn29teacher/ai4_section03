from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree
from package_app import ROOT, FILES, inventory, pack

with TemporaryDirectory() as tmp:
    source = copytree(ROOT / "service", Path(tmp) / "copy")
    for name in (".env", "demo.pem", "notes.txt"):
        (source / name).write_text("FAKE DATA ONLY", encoding="utf-8")
    target = Path(tmp) / "test.tar.gz"
    pack(source, target)
    names = inventory(target)
    assert names == list(FILES)
    print("폴더", len(list(source.iterdir())), "개 | 묶음", len(names), "개")
    print("추가 파일 포함", sorted(set(names) - set(FILES)))
