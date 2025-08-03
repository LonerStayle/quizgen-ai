from retriever.retriever import get_retriever
from workflow.work_flow import workflow,State
def main():
    init = State(retriever=get_retriever(), seed="userA-20250802", difficulty="medium", topic_hint="모형 성능평가, 가설검정")

    # 1) 문제지 생성/검수
    s1 = workflow.invoke(init)
    paper = s1.paper

    # 2) (예) 사용자가 제출했다고 가정
    fake_answers = {"answers":[
        {"id": paper.items[0].id, "value":"B"},
        {"id": paper.items[1].id, "value":"정규성은 모평균/분산 추정에..."},
        # ...
    ]}
    s2 = workflow.invoke(State(**s1.model_dump(), answers=fake_answers))
    print("GRADE:", s2.grading)


if __name__ == "__main__":
    main()
