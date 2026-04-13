# agent/nodes.py
from langchain_openai import ChatOpenAI
from scrapper.scraper import scrape_jobs
from resume.generator import generate_resume
from langchain_ollama import ChatOllama
from typing import TypedDict, List, Optional
from agent.state import AgentState

llm = ChatOllama(model="gemma4")

def classify_intent(state: AgentState) -> AgentState:
    """Ask the LLM what the user wants to do."""
    # response = llm.invoke(f"""
    # User said: "{state['user_message']}"
    # Classify intent as one of: search_jobs, generate_resume, submit_application, general_chat
    # Return only the intent label.
    # """)

    response = llm.invoke({state['user_message']})
    return {**state, "user_message": response.content.strip()}

def run_scraper(state: AgentState) -> AgentState:
    """Scrape job listings and store them in state."""
    jobs = scrape_jobs(query=state['user_message'])
    return {**state, "job_listings": jobs}

def run_resume_generator(state: AgentState) -> AgentState:
    """Generate a tailored resume for the selected job."""
    resume = generate_resume(
        job=state['selected_job'],
        profile=state['user_profile']
    )
    return {**state, "generated_resume": resume}

def run_submitter(state: AgentState) -> AgentState:
    """Automate form submission if user approved."""
    #if state['approved']:
        #submit_application(state['selected_job'], state['generated_resume'])
    #return state