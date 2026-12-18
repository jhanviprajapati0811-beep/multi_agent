from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph,START,END
from typing import TypedDict

api_key = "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"

llm = ChatOpenAI( model = "gpt-4o",api_key = api_key)

class State(TypedDict):
    topic:str
    rounds:int
    arguments: list
    
def llm_call(role, prompt):
    response=llm.invoke([
        ("system","you are a professional debator"+role),
        ("user",prompt)
    ])
    return response.content

def create_dialog(arg_list):
    str1=""
    for arg in arg_list:
        str1=str1+arg[0]+":"+arg[1]+"\n"
    return str1

def debetor_pro(s):
    argument = llm_call(
        f'you are supporter of the topic: {s["topic"]}',
        f'also counter the opponent argument, give answer in 2 lines. '
        f'these are previous arguments: {create_dialog(s["arguments"])}'
    )

    args = s["arguments"] + [("pro", argument)]
    print("pro:::", argument)

    return {"arguments": args, "rounds": s["rounds"] + 1}

def debetor_anti(s):
    argument = llm_call(
        f'you are opponent of the topic: {s["topic"]}',
        f'also counter the supporter argument, give answer in 2 lines. '
        f'these are previous arguments: {create_dialog(s["arguments"])}'
    )

    args = s["arguments"] + [("anti", argument)]
    print("anti:::", argument)

    return {"arguments": args, "rounds": s["rounds"] + 1}
grapth_debate = StateGraph(State)

def route(s):
    if s["rounds"]>6:
        return END
    elif s["rounds"]%2==0:
        return "debator_pro"
    else:
        return "debator_anti"

grapth_debate.add_node("debator_pro",debetor_pro)
grapth_debate.add_node("debator_anti",debetor_anti)

grapth_debate.add_edge(START,"debator_pro")
grapth_debate.add_conditional_edges("debator_pro",route)

app=grapth_debate.compile()

result = app.invoke({
    "topic": "will AI take human jobs",
    "rounds": 0,
    "arguments": []
})
