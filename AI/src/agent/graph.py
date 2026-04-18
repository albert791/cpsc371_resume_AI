from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any, Dict, Optional, Literal

from langgraph.graph import StateGraph, END
from langgraph.runtime import Runtime
from typing_extensions import TypedDict
from pydantic import BaseModel
from langchain_ollama import ChatOllama


class Route(BaseModel):
    route: Literal["resume", "chat"]


llm = ChatOllama(model="gemma4")


class Context(TypedDict):
    my_configurable_param: str


@dataclass
class State:
    user_message: Optional[str] = "temp"
    intent: str = "chat"
    resume: str = "temp"


async def router(state: State, runtime: Runtime[Context]) -> Dict[str, Any]:
    llm_route = llm.with_structured_output(Route)

    messages = [
        (
            "system",
            """
you are an assistant and you need to classify the users query into one of these categories: resume, chat.
If the user wants to generate a resume, return resume.
If the user wants anything else return chat.
For all cases return your answer as a dictionary object.
""",
        ),
        ("human", str(state.user_message)),
    ]

    response = llm_route.invoke(messages)
    return {"intent": response.route}


async def chat(state: State, runtime: Runtime[Context]) -> Dict[str, Any]:
    messages = [
        (
            "system",
            "you are a job hunting consultant, you are an expert at helping and advising your client on finding jobs",
        ),
        ("human", str(state.user_message)),
    ]

    response = llm.invoke(messages)
    return {"user_message": response}


async def resume(state: State, runtime: Runtime[Context]) -> Dict[str, Any]:
    resume_input_path = os.path.join(os.getcwd(), "resume_input.json")

    # with open(resume_input_path, "r", encoding="utf-8") as file:
    #     resume = file.read()

    messages = [
        (
            "system",
            "You are a helpful assistant that creates resumes in markdown format for users. Use only the information provided in the resume_input.json content. Do not invent anything.",
        ),
        (
            "human",
            f"""
The user's parsed profile JSON is:
{state.resume}

The request is:
{str(state.user_message)}

Generate the final resume in clean markdown format.
""",
        ),
    ]

    response = llm.invoke(messages)
    return {"user_message": response}


def route_by_intent(state: State) -> str:
    intent = state.intent
    if intent == "resume":
        return "resume"
    return "chat"


graph = (
    StateGraph(State, context_schema=Context)
    .add_node(router)
    .add_node(resume)
    .add_node(chat)
    .add_edge("__start__", "router")
    .add_conditional_edges("router", route_by_intent, {"resume": "resume", "chat": "chat"})
    .add_edge("resume", END)
    .add_edge("chat", END)
    .compile(name="New Graph")
)