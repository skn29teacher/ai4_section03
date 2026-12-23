import subprocess

probe = """
from pathlib import Path
import os
from api import app
print('작업 폴더', Path.cwd(), '| UID', os.getuid())
print('API', sorted(r.path for r in app.routes if r.path in ['/health', '/review']))
assert Path.cwd() == Path('/app') and os.getuid() == 10001
assert {'/health', '/review'} <= {r.path for r in app.routes}
"""
subprocess.run(["docker", "run", "--rm", "--network", "none",
                "day51-review:1.0", "python", "-c", probe], check=True)
