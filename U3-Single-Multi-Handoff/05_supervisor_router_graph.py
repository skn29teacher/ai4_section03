import asyncio
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.types import Command
from pydantic import BaseModel, Field
from typing_extensions import TypedDict

load_dotenv()

WorkerRoute = Literal["sales_worker", "support_worker", "billing_worker", "general_worker"]
CONFIDENCE_THRESHOLD = 0.6




class RouteDecision(BaseModel):
    next_worker: WorkerRoute = Field(
        description="요청을 처리할 담당 노드 (sales_worker, support_worker, billing_worker, general_worker 중 택1)"
    )
    confidence: float = Field(ge=0.0, le=1.0, description="분류 확신도 (0.0~1.0)")
    reason: str = Field(description="해당 담당자를 고른 이유 한 줄 요약")