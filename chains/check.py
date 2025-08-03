# check.py
from pydantic import BaseModel
from typing import List, Optional, Union
from langchain_core.output_parsers import PydanticOutputParser
from langchain.prompts import ChatPromptTemplate
from config import llm_chk
from prompts import CHK_SYS
from schemas.models import Paper


class Issue(BaseModel):
    issue: str
    details: Optional[str] = None

class CheckResult(BaseModel):
    ok: bool
    issues: List[Union[str, Issue]] = []
    suggestion: Optional[dict] = None

parser = PydanticOutputParser(pydantic_object=CheckResult)

parser = PydanticOutputParser(pydantic_object=CheckResult)

CHK_PROMPT = ChatPromptTemplate.from_messages([
    ("system", CHK_SYS + "\n{format_instructions}"),
    ("human", """검수 대상 문제지(JSON):
{paper_json}

필요 시 suggestion에 '완성된 Paper' 형태의 JSON을 넣으세요.""")
]).partial(format_instructions=parser.get_format_instructions())

def _flatten_issues(issues):
    flat = []
    for x in issues:
        if isinstance(x, str):
            flat.append(x)
        else:
            # Issue -> 문자열로 정규화
            msg = x.issue
            if x.details:
                msg = f"{msg} — {x.details}"
            flat.append(msg)
    return flat

def check_paper(paper: Paper):
    result: CheckResult = (CHK_PROMPT | llm_chk | parser).invoke(
        {"paper_json": paper.model_dump_json()}
    )
    # 필요하면 문자열 리스트로 정규화
    result_issues = _flatten_issues(result.issues)

    if result.ok:
        return True, paper
    if result.suggestion:
        return False, Paper.model_validate(result.suggestion)
    # ok=False, suggestion 없음 → issues만 남김(로그/디버그용)
    # print(result_issues)
    return False, paper

# from prompts import CHK_SYS
# from langchain.prompts import ChatPromptTemplate
# from langchain.schema import StrOutputParser
# from schemas.models import Paper
# from config import llm_chk
# import json


# CHK_PROMPT = ChatPromptTemplate.from_messages([
#     ("system", CHK_SYS),
#     ("human", """검수 대상 문제지(JSON):
# {paper_json}

# 필요 시 수정 제안(suggestion)에 '완성된 Paper' 형태로 반환하세요.""")
# ])

# def check_paper(paper: Paper):
#     chain = CHK_PROMPT | llm_chk | StrOutputParser()
#     resp = chain.invoke({"paper_json": paper.model_dump_json()})
#     data = json.loads(resp)
#     ok = data.get("ok", False)
#     if ok:
#         return True, paper
#     # 제안된 수정안 있으면 반영
#     suggestion = data.get("suggestion")
#     if suggestion:
#         return False, Paper.model_validate(suggestion)
#     else:
#         return False, paper