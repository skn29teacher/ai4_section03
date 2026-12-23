from contextlib import asynccontextmanager
import asyncssh
import httpx
from runtime import HOST, SERVER_PORT


@asynccontextmanager
async def tunnel(port=18551):
    # 실습마다 새 키를 만들고 메모리에서만 사용합니다.
    host_key = asyncssh.generate_private_key("ssh-ed25519")
    client_key = asyncssh.generate_private_key("ssh-ed25519")

    class LabServer(asyncssh.SSHServer):
        def public_key_auth_supported(self):
            return True

        def validate_public_key(self, username, key):
            return username == "student" and key == client_key.convert_to_public()

        def connection_requested(self, dest_host, dest_port, orig_host, orig_port):
            return (dest_host, dest_port) == (HOST, SERVER_PORT)

    # 외부에서 접속할 수 없는 루프백 주소에 임시 SSH 서버를 띄웁니다.
    async with asyncssh.listen(HOST, 0, server_factory=LabServer,
                               server_host_keys=[host_key]) as server:
        ssh_port = server.get_port()
        public = host_key.export_public_key().decode().strip()
        trusted = asyncssh.import_known_hosts(f"[{HOST}]:{ssh_port} {public}\n")
        async with asyncssh.connect(HOST, ssh_port, username="student", config=None,
                                    known_hosts=trusted, client_keys=[client_key],
                                    agent_path=None) as conn:
            async with await conn.forward_local_port(HOST, port, HOST, SERVER_PORT):
                async with httpx.AsyncClient(base_url=f"http://{HOST}:{port}",
                                             trust_env=False, timeout=5) as api:
                    yield api
