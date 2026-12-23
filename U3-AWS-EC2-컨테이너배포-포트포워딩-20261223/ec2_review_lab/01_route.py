import platform
import subprocess

if __name__ == "__main__":
    print("PC:", platform.system(), platform.python_version())
    cmd = ["docker", "version", "--format", "{{.Server.Os}}/{{.Server.Arch}} {{.Server.Version}}"]
    print("Docker:", subprocess.check_output(cmd, encoding="utf-8").strip())
    print("PC 127.0.0.1:18551 -> SSH -> EC2 127.0.0.1:18550 -> API 8000")
