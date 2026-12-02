from langgraph.graph import StateGraph, START, END
from typing import TypedDict

from langgraph.checkpoint.memory import InMemorySaver

class State(TypedDict):
    foo:list[int]
    a:int
    b:int


def chatbot(state:State) -> State:

    return {"a": state["a"] + 1}


def human(state:State) -> State:

    return {"b": state["b"] + 1}


def tools(state:State) -> State:

    return {"foo": state["foo"] + [state["a"] + state["b"]]}


#条件边函数
def cond_edge(state:State) -> str:

    if state["a"] > 10:
        return END
    elif state["a"] % 3 == 0:
        return "human"
    else:
        return "tools"


graph = StateGraph(State)

graph.add_node("chatbot", chatbot)
graph.add_node("human", human)
graph.add_node("tools", tools)

graph.add_edge(START, "chatbot")

graph.add_conditional_edges("chatbot", cond_edge, ["human", "tools", END])

graph.add_edge("human", "chatbot")
graph.add_edge("tools", "chatbot")


checkpoint = InMemorySaver()

compiled_graph = graph.compile(checkpointer=checkpoint)

#同一个 thread_id 共享记忆
config = {"configurable": {"thread_id": "1"}}

#第一轮
res = compiled_graph.invoke({"a": 1, "b": 2, "foo": []}, config)
print(res)

#第二轮：不传 foo，也能读到上一轮的记忆
res2 = compiled_graph.invoke({"a": 1, "b": 2}, config)
print(res2)

#第三轮
res3 = compiled_graph.invoke({"a": 1, "b": 2}, config)
print(res3)

#查看当前记忆
print(compiled_graph.get_state(config).values)
