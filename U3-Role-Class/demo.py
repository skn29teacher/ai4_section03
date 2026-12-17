

"""Mendeley Data에서 요기요 한국어 리뷰 CSV를 내려받습니다."""

import hashlib
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import Request, urlopen
from zipfile import ZipFile


# Mendeley Data v2, DOI 10.17632/rnyrpzyw3h.2, CC BY 4.0
YOGIYO_ARCHIVE_URL = "https://data.mendeley.com/public-api/zip/rnyrpzyw3h/download/2"
YOGIYO_ARCHIVE_MEMBER = (
    "Bias-Free Dataset of Food Delivery App Reviews with Data Poisoning Attacks/"
    "Reviews Written in Korean.csv"
)
YOGIYO_REVIEW_SHA256 = "1dc78b0bc2542f16e24e24c77048bc564d36d172e514a42b5397424b9e38605b"
YOGIYO_REVIEW_PATH = Path(__file__).resolve().parent / "data" / "yogiyo_reviews.csv"


def download_yogiyo_reviews(destination: Path = YOGIYO_REVIEW_PATH) -> Path:
    if destination.is_file():
        return destination

    destination.parent.mkdir(parents=True, exist_ok=True)
    checksum = hashlib.sha256()
    request = Request(YOGIYO_ARCHIVE_URL, headers={"User-Agent": "Mozilla/5.0"})
    with urlopen(request, timeout=30) as response:
        archive_data = BytesIO(response.read())

    # 검증이 끝난 파일만 최종 경로에 저장합니다.
    with TemporaryDirectory(dir=destination.parent) as temp_dir:
        temp_path = Path(temp_dir) / destination.name
        with ZipFile(archive_data) as archive:
            with archive.open(YOGIYO_ARCHIVE_MEMBER) as review_file, temp_path.open("wb") as file:
                while chunk := review_file.read(1024 * 1024):
                    file.write(chunk)
                    checksum.update(chunk)

        if checksum.hexdigest() != YOGIYO_REVIEW_SHA256:
            raise ValueError("다운로드한 요기요 리뷰 CSV의 SHA-256이 원본과 다릅니다.")

        temp_path.replace(destination)

    return destination


if __name__ == "__main__":
    print(f"요기요 리뷰 CSV 경로: {download_yogiyo_reviews()}")


# 1. 데이터 추출(평점 1 ~ 2 기타등등  긍정/부정)
# 2. 리서처가 데이터에서 특징추출
# 3. writer(보고서)  리서처가 추출한 데이터를 통해 사용자의 도메인에맞는 출력
# 4. 리뷰어 : writer의 내용을 점검(정해진 규칙)해서 threashold(임계치 기준) 통과하면 
    # else  피드백의견을 담아서 다시 리처시에게 지시
# 5. 정식 리포트 발행

