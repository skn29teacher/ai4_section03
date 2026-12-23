import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FILES = (".dockerignore", "Dockerfile", "api.py", "requirements.txt", "review_graph.py")
BUNDLE = ROOT / "day51-service.tar.gz"


def pack(source, target):
    with tarfile.open(target, "w:gz") as archive:
        for name in FILES:
            path = source / name
            if path.is_symlink() or not path.is_file():
                raise ValueError(name)
            archive.add(path, arcname=name, recursive=False)


def inventory(target):
    with tarfile.open(target, "r:gz") as archive:
        return [m.name for m in archive if m.isfile()]


if __name__ == "__main__":
    pack(ROOT / "service", BUNDLE)
    names = inventory(BUNDLE)
    assert names == list(FILES)
    print(BUNDLE.name, len(names), "개")
    print(*names)
