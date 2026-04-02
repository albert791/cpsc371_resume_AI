# agent/state.py
from typing import TypedDict, List, Optional

class AgentState(TypedDict):
    user_message: str           # what the user typed
    intent: str                 # "search_jobs", "generate_resume", "submit"
    job_listings: List[dict]    # scraped jobs
    selected_job: Optional[dict]
    user_profile: dict          # base resume data
    generated_resume: Optional[str]
    approved: bool              # did user approve the resume?
    messages: List[dict]        # full chat history