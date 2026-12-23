from urllib.parse import urlsplit

server_port, container_port = 18550, 8000
for pc_port in (18551, 18552):
    url = f"http://127.0.0.1:{pc_port}/health"
    forward = f"127.0.0.1:{pc_port}:127.0.0.1:{server_port}"
    publish = f"127.0.0.1:{server_port}:{container_port}"
    assert urlsplit(url).port == pc_port
    print(url, "| -L", forward, "| -p", publish)
