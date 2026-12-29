"""Docker가 컨테이너 안에서 실행한다. 이 파일의 종료 코드는 앱 종료 코드와 별개다."""
import sys
from urllib.request import urlopen

try:
    with urlopen("http://127.0.0.1:8000/health", timeout=2.5) as response:
        print(response.read().decode())
except OSError as error:
    print(error)
    sys.exit(1)
