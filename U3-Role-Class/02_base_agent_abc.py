import os
import time
from abc import ABC, abstractmethod
from typing import Any

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

load_dotenv()

class RoleSpec(BaseModel):
    '''역활 하나의 정체성과 행동 규칙을 담는 명세 모델'''
    name:str = Field(description="역활 이름(예 Reacher, Writer)")
    goal : str = Field(description="이 역활이 담당해야 할 단일 목표")
    constraints : list[str] = Field(default_factory=list,description="반드시 지켜야 할 제약 목록")
    output_format:str = Field(description="결과물 출력 형식 안내")

class AgentResult(BaseModel):
    '''모든 에이전트가 공통 형식으로 돌려주는 실행 결과'''
    role_name:str
    content: str
    elapsed_sec:float

class BaseRoleAgent(ABC):
    '''모든 에이전트가 상속받는 추상 클래스'''
    