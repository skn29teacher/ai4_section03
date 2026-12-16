# 깐깐한 리뷰어
# 파이썬 : 규칙기반 - 정확
# LLM : 의미또는 문맥을 통한 맥락파악 - 환각

# 평가 : 규칙위반이 N건 나올때마다 점수에서 10점씩 차감 간단한 공식

import json
import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI
from pydantic import BaseModel, Field

load_dotenv()

SHOPPING_URL = "https://raw.githubusercontent.com/bab2min/corpus/master/sentiment/naver_shopping.txt"