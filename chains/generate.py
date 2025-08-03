from langchain.prompts import ChatPromptTemplate
from langchain.schema import StrOutputParser
from langchain_core.output_parsers import JsonOutputParser
from langchain.schema import OutputParserException  # 예외 타입

import json, uuid, re, time
from prompts import GEN_SYS
from schemas.models import Paper
from config import llm_gen

# 1) 기본 파서
base_parser = JsonOutputParser(pydantic_object=Paper)


GEN_PROMPT = ChatPromptTemplate.from_messages([
    ("system", GEN_SYS),
    ("human",
"""아래는 참고 컨텍스트입니다:
<CTX>
{context}
</CTX>

요구사항:
- 난이도: {difficulty}
- 토픽 힌트: {topic_hint}
- 문항수: {n_items}
- 랜덤 시드: {seed}

출력 조건(아주 중요):
{format_instructions}
""")
]).partial(format_instructions=base_parser.get_format_instructions())

def format_context(docs):
    return "\n\n".join(
        f"[{d.metadata.get('source')} p.{d.metadata.get('page')}]\n{d.page_content[:1200]}"
        for d in docs
    )


base_chain = GEN_PROMPT | llm_gen | base_parser

def assert_instance_like(obj: dict):
    # 스키마(=JSON Schema) 흔적이면 실패로 간주
    if any(k in obj for k in ("$schema", "$defs", "properties", "title", "description", "type")) and "items" not in obj:
        raise OutputParserException("Model returned schema, not an instance.")
    # 최소 키 검사
    for k in ("seed", "difficulty", "items"):
        if k not in obj:
            raise OutputParserException(f"Missing required key: {k}")

def invoke_with_retry(chain, inputs, attempts=3, delay=0.6):
    last_err = None
    for i in range(attempts):
        try:
            result = chain.invoke(inputs)          # 이미 파싱된 dict
            assert_instance_like(result)           # 🔎 결과 검증
            return result
        except OutputParserException as e:
            last_err = e
            if i < attempts - 1:
                time.sleep(delay)
            else:
                raise
    raise last_err

def generate_paper(retriever, n_items=4, difficulty="medium", topic_hint=None, seed=None):
    seed = seed or str(uuid.uuid4())[:8]

    print("여기 들어와?44")
    ctx_docs = retriever.get_relevant_documents(topic_hint or "전체 범위")
    ctx = format_context(ctx_docs)

    result = invoke_with_retry(
        base_chain,
        {
            "context": ctx,
            "difficulty": difficulty,
            "topic_hint": topic_hint,
            "n_items": n_items,
            "seed": seed,
        },
        attempts=3,   # 필요시 조절
        delay=0.7,    # 필요시 조절
    )

    print("여기 들어와?55")
    # result는 이미 파싱된 dict/Pydantic 호환
    return Paper.model_validate(result)
