from pydantic import BaseModel
from typing import List, Optional, Literal

class ChoiceItem(BaseModel):
     # "A","B","C","D"
    key: str
    text: str

class QAItem(BaseModel):
    id: str
    # 객관식/단답/서술
    type: Literal["mcq","short","long"]
    question: str
    choices: Optional[List[ChoiceItem]] = None
    # 정답(객관식은 key, 주관식은 키워드/모범답안 요약)
    answer: Optional[str] = None
    rationale: Optional[str] = None

class Paper(BaseModel):
    seed: str
    difficulty: Literal["easy","medium","hard"]
    topic_hint: Optional[str] = None
    items: List[QAItem]