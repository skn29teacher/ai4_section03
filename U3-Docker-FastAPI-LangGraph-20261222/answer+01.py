import subprocess

subprocess.run(["docker", "pull", "python:3.13-slim"], check=True)
subprocess.run(["docker", "image", "inspect", "python:3.13-slim", "--format",
                "{{.Os}}/{{.Architecture}}"], check=True)
subprocess.run(["docker", "run", "--rm", "--network", "none",
                "python:3.13-slim", "python", "--version"], check=True)
