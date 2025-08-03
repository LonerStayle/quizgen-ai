from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from schemas.models import Paper
from chains.generate import generate_paper
from chains.check import check_paper
from chains.grade_answer import grade_answers


class State(BaseModel):
    retriever: Any
    seed: str
    difficulty: str = "medium"
    topic_hint: Optional[str] = None
    paper: Optional[Paper] = None
    check_passed: bool = False
    answers: Optional[Dict[str, Any]] = None
    grading: Optional[Dict[str, Any]] = None
    loops: int = 0

def node_generate(state: State):
    print("여기 들어와?33")
    paper = generate_paper(state.retriever, n_items=8, difficulty=state.difficulty,
                           topic_hint=state.topic_hint, seed=state.seed)
    state.paper = paper
    print("여기 들어와?66")
    return state

def node_check(state: State):
    ok, new_paper = check_paper(state.paper)
    state.check_passed = ok
    state.paper = new_paper
    state.loops += 1
    return state


def node_grade(state: State):
    if not state.answers:
        return state
    state.grading = grade_answers(state.paper, state.answers)
    return state


def cond_after_check(state: State):
    if state.check_passed or state.loops >= 2:
        return "grade"
    return "generate"


graph = StateGraph(State)
graph.add_node("generate", node_generate)
graph.add_node("check", node_check)
graph.add_node("grade", node_grade)

graph.set_entry_point("generate")
graph.add_edge("generate", "check")
graph.add_conditional_edges("check", cond_after_check, {"generate":"generate", "grade":"grade"})
graph.add_edge("grade", END)
workflow = graph.compile()