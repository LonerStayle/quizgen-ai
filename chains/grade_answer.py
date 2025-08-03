from langchain.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from schemas.models import Paper
from config import llm_grd 
from typing import Dict, Any
from prompts import GRD_SYS
import json

GRD_PROMPT = ChatPromptTemplate.from_messages([
    ("system", GRD_SYS),
    ("human", """문제지(JSON):
{paper_json}

응답(JSON)  # {"answers": [{"id": "...","value": "A" or "서술답안"} ...]}
{answer_json}

모범답안 대비 채점하고, 항목별 세부와 최종 피드백을 주세요.""")
])

def grade_answers(paper: Paper, answers: Dict[str, Any]):
    chain = GRD_PROMPT | llm_grd | StrOutputParser()
    resp = chain.invoke({
        "paper_json": paper.model_dump_json(),
        "answer_json": json.dumps(answers, ensure_ascii=False)
    })
    return json.loads(resp)