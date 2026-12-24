# api.py 상단에 추가
from datetime import datetime

import psycopg
from fastapi import HTTPException, Path, FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from botocore.exceptions import ClientError, BotoCoreError

from database import get_resource
from storage import read_s3_resource


# 1. RDS 리소스 응답 모델
class ResourceInfo(BaseModel):
    id: int
    resource_name: str
    description: str | None
    storage_type: str
    region: str
    bucket_name: str
    object_key: str
    content_type: str
    encoding: str | None
    created_at: datetime


# 2. 최종 API 응답 모델
class ResourceResponse(BaseModel):
    resource: ResourceInfo
    content: str
    file_size: int
    content_type: str
    last_modified: datetime

app = FastAPI(docs_url=None)


@app.get("/docs", include_in_schema=False, response_class=HTMLResponse)
def swagger_docs():
    # 복사·다운로드용 JSON은 유지하고 화면에 표시하는 content만 줄바꿈한다.
    return r"""
    <!doctype html>
    <html lang="ko">
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>FastAPI - Swagger UI</title>
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.36.0/swagger-ui.css">
    </head>
    <body>
        <div id="swagger-ui"></div>
        <script src="https://cdn.jsdelivr.net/npm/swagger-ui-dist@5.36.0/swagger-ui-bundle.js"></script>
        <script>
        function displayResource(text) {
            if (typeof text !== "string" || !text.includes('"content": ')) return text;
            let data;
            try {
                data = JSON.parse(text);
            } catch {
                return text;
            }
            if (!data?.resource || typeof data.content !== "string" ||
                !/[\r\n]/.test(data.content)) return text;

            const field = '"content": ' + JSON.stringify(data.content);
            return text.replace(field, () => '"content": "' + data.content + '"');
        }

        SwaggerUIBundle({
            url: "./openapi.json",
            dom_id: "#swagger-ui",
            deepLinking: true,
            plugins: [() => ({
                wrapComponents: {
                    SyntaxHighlighter: (Original, system) => props =>
                        system.React.createElement(Original, props, displayResource(props.children))
                }
            })]
        });
        </script>
    </body>
    </html>
    """

# 3. 기존 리소스 조회 API 수정
@app.get(
    "/resources/{resource_id}",
    response_model=ResourceResponse,
    summary="RDS 리소스 정보 및 S3 파일 내용 조회"
)
def get_resource_by_id(
    resource_id: int = Path(
        ...,
        ge=1,
        description="조회할 리소스 ID"
    )
):

    # 4. RDS 데이터베이스 조회
    try:
        resource = get_resource(resource_id)

    except psycopg.Error as error:
        raise HTTPException(
            status_code=503,
            detail="RDS 데이터베이스 연결 또는 조회에 실패했습니다."
        ) from error

    # 5. 리소스 존재 여부 확인
    if resource is None:
        raise HTTPException(
            status_code=404,
            detail="해당 리소스가 존재하지 않습니다."
        )

    # 6. S3 파일 조회
    try:
        result = read_s3_resource(resource)

    # 7. AWS 서비스 응답 오류 처리
    except ClientError as error:

        error_code = error.response["Error"]["Code"]

        if error_code == "NoSuchKey":
            raise HTTPException(
                status_code=404,
                detail="S3에 해당 파일이 존재하지 않습니다."
            ) from error

        if error_code == "NoSuchBucket":
            raise HTTPException(
                status_code=502,
                detail="등록된 S3 버킷이 존재하지 않습니다."
            ) from error

        if error_code == "AccessDenied":
            raise HTTPException(
                status_code=502,
                detail="S3 접근 권한을 확인하세요."
            ) from error

        raise HTTPException(
            status_code=502,
            detail="S3 서비스 요청에 실패했습니다."
        ) from error

    # 8. Boto3 인증 및 네트워크 오류 처리
    except BotoCoreError as error:
        raise HTTPException(
            status_code=502,
            detail="AWS 인증 또는 네트워크 연결에 실패했습니다."
        ) from error

    # 9. 파일 인코딩 오류 처리
    except (UnicodeDecodeError, LookupError) as error:
        raise HTTPException(
            status_code=415,
            detail="파일 인코딩을 확인하세요."
        ) from error

    # 10. storage.py의 파일 형식 및 크기 검증 오류 처리
    except ValueError as error:
        raise HTTPException(
            status_code=422,
            detail=str(error)
        ) from error

    # 11. Pydantic 응답 모델을 이용한 결과 반환
    return ResourceResponse(
        resource=ResourceInfo(**resource),
        content=result["content"],
        file_size=result["file_size"],
        content_type=result["content_type"],
        last_modified=result["last_modified"]
    )
