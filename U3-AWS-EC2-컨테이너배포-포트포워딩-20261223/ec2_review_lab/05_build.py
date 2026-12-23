import subprocess
from package_app import BUNDLE, FILES, inventory

assert inventory(BUNDLE) == list(FILES)
with BUNDLE.open("rb") as source:
    subprocess.run(["docker", "build", "-t", "day51-review:1.0", "-"],
                   stdin=source, check=True)
subprocess.run(["docker", "image", "inspect", "day51-review:1.0", "--format",
                "{{.Os}}/{{.Architecture}} | {{.Config.WorkingDir}} | {{.Config.User}}"],
               check=True)
