from fastapi import FastAPI
from pydantic import BaseModel, Field
import socket
import platform

app = FastAPI()

class Inquiry(BaseModel):
    name:str = Field(min_length=1)
    message:str = Field(min_length=1)

@app.get("/")    
def root():
    return {
        "status" : "ok"
    }

@app.get("/server-info")
def server_info():
    return{
        "hostname":socket.gethostname(),
        "os":platform.system(),
        "python_version":platform.python_version()
    }
@app.post('/inquiry',status_code=201)
def create_inquiry(inquiry:Inquiry):
    return{
        "status":"success",
        "name":inquiry.name,
        "message":inquiry.message,
        "answer":'고객님의 문의가 접수되었습니다.'
    }
# python -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload