"""LangGraph single-node graph template.

Returns a predefined response. Replace logic and configuration as needed.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict

from langgraph.graph import StateGraph, END
from langgraph.runtime import Runtime
from typing_extensions import TypedDict

#from langchain_openai import ChatOpenAI
# from scrapper.scraper import scrape_jobs
# from resume.generator import generate_resume
from langchain_ollama import ChatOllama
from typing import TypedDict, List, Optional
#from agent.state import AgentState








"""
general process for resume generation:

markdown

then run report lab json to pdf?

convert markdown to docx
pip install markdowntodocx



use unsloth for training 
"""


















llm = ChatOllama(model="gemma4")


class Context(TypedDict):
    """Context parameters for the agent.

    Set these when creating assistants OR when invoking the graph.
    See: https://langchain-ai.github.io/langgraph/cloud/how-tos/configuration_cloud/
    """

    my_configurable_param: str


@dataclass
class State:
    """Input state for the agent.

    Defines the initial structure of incoming data.
    See: https://langchain-ai.github.io/langgraph/concepts/low_level/#state
    """

    user_message: Optional[str] = "temp"          # what the user typed
    # intent: str                 # "search_jobs", "generate_resume", "submit"
    # job_listings: List[dict]    # scraped jobs
    # selected_job: Optional[dict]
    # user_profile: dict          # base resume data
    # generated_resume: Optional[str]
    # approved: bool              # did user approve the resume?
    # messages: List[dict]        # full chat history


async def call_model(state: State, runtime: Runtime[Context]) -> Dict[str, Any]:
    """Process input and returns output.

    Can use runtime context to alter behavior.
    """
    with open('resume_input.json', 'r') as file:
        resume = file.read()

    messages = [
    (
        "system", "You are a helpful assistant that creates resumes in markdown format for users.",
    ),
    ("human", f"""your client has this information {resume}, generate a resume for them to use, using markdown text markup format"""),
    ]

    response = llm.invoke(messages)
    return {
        "user_message": response
        #f"Configured with {(runtime.context or {}).get('my_configurable_param')}"
    }

# async def classify_intent(state: State, runtime: Runtime[Context]) -> Dict[str, Any]:
#     """Ask the LLM what the user wants to do."""
#     # response = llm.invoke(f"""
#     # User said: "{state['user_message']}"
#     # Classify intent as one of: search_jobs, generate_resume, submit_application, general_chat
#     # Return only the intent label.
#     # """)

#     response = llm.invoke({state['user_message']})
#     return {**state, "user_message": response.content.strip()}



# #run job scrapper to look for jobs
# async def run_scraper(state: State, runtime: Runtime[Context]) -> Dict[str, Any]:
#     """Scrape job listings and store them in state."""
#     jobs = scrape_jobs(query=state['user_message'])
#     return {**state, "job_listings": jobs}


# #generate a resume
# async def run_resume_generator(state: State, runtime: Runtime[Context]) -> Dict[str, Any]:
#     """Generate a tailored resume for the selected job."""
#     resume = generate_resume(
#         job=state['selected_job'],
#         profile=state['user_profile']
#     )
#     return {**state, "generated_resume": resume}


# #submit a resume stretch goal
# async def run_submitter(state: State, runtime: Runtime[Context]) -> Dict[str, Any]:
#     """Automate form submission if user approved."""
#     #if state['approved']:
#         #submit_application(state['selected_job'], state['generated_resume'])
#     #return state

# async def route_by_intent(state: State) -> str:
#     """This is an edge — it decides which node to go to next."""
#     intent = state.get("intent", "")
#     if intent == "search_jobs":
#         return "scraper"
#     elif intent == "generate_resume":
#         return "resume_generator"
#     elif intent == "submit_application":
#         return "submitter"
#     else:
#         return END  # general chat, just respond
    
# Define the graph
graph = (
    StateGraph(State, context_schema=Context)
    .add_node(call_model)
    # .add_node(classify_intent)
    # .add_node(run_scraper)
    # .add_node(run_resume_generator)
    # .add_node(run_submitter)
    .add_edge("__start__", "call_model")
    .compile(name="New Graph")
)



