import subprocess

script = """
import os
from pathlib import Path
files = sorted(p.name for p in Path('/app').iterdir())
print('UID', os.getuid(), 'GID', os.getgid())
print('앱 폴더', files)
assert (os.getuid(), os.getgid()) == (10001, 10001)
assert files == ['api.py', 'requirements.txt', 'review_graph.py']
"""
subprocess.run(["docker", "run", "--rm", "--network", "none",
                "day50-review:1.0", "python", "-c", script], check=True)
