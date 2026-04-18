import asyncio
import os
import sys
from langgraph_sdk import get_client


# Add AI/src to Python path so we can import the LangGraph app
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, ".."))
AI_SRC = os.path.join(PROJECT_ROOT, "AI", "src")

if AI_SRC not in sys.path:
    sys.path.insert(0, AI_SRC)

#from agent.graph import graph


async def generate_resume(job: dict, profile: dict) -> str:
    """
    Uses the LangGraph workflow instead of calling ChatOpenAI directly.
    The parsed resume profile and target job description are packed into
    one prompt and sent to the graph with intent='resume'.
    """

    user_message = f"""
Create a tailored, ATS-friendly resume for the following job.

Job title:
{job.get("title", "Target Role")}

Job description:
{job.get("description", "")}

Candidate profile:
{profile}

Important rules:
- Use only information from the candidate profile
- Do not invent experience, skills, or education
- Format the result as a clean plain-text resume
- Include standard sections when relevant
"""

    # async def run_graph():
    #     result = await graph.ainvoke(
    #         {
    #             "user_message": user_message,
    #             "intent": "resume",
    #         }
    #     )
    #     return result

    # result = asyncio.run(run_graph())

    client = get_client( 
        url="http://127.0.0.1:2024",
        api_key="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"
    )


    assistants = await client.assistants.search()

    # We auto-create an assistant for each graph you register in config.
    agent = assistants[0]

    # Start a new thread
    thread = await client.threads.create()

    # Start a streaming run
    
    result = await client.runs.wait(thread['thread_id'], agent['assistant_id'], input={"user_message": user_message, "resume": profile})
    # print(result)

    output = result.get("user_message", "").get("content", "")
    print(output)
    # if hasattr(output, "content"):
    #     return output

    return str(output)