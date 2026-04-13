# agent/graph.py
from langgraph.graph import StateGraph, END
from agent.state import AgentState
from agent.nodes import classify_intent, run_scraper, run_resume_generator, run_submitter

def route_by_intent(state: AgentState) -> str:
    """This is an edge — it decides which node to go to next."""
    intent = state.get("intent", "")
    if intent == "search_jobs":
        return "scraper"
    elif intent == "generate_resume":
        return "resume_generator"
    elif intent == "submit_application":
        return "submitter"
    else:
        return END  # general chat, just respond

# Build the graph
builder = StateGraph(AgentState)

builder.add_node("classify_intent", classify_intent)
builder.add_node("scraper", run_scraper)
builder.add_node("resume_generator", run_resume_generator)
builder.add_node("submitter", run_submitter)

builder.set_entry_point("classify_intent")

# # Conditional edge — after classifying intent, branch to the right module
# builder.add_conditional_edges("classify_intent", route_by_intent)

# # After each module, end the current turn
# builder.add_edge("scraper", END)
# builder.add_edge("resume_generator", END)
# builder.add_edge("submitter", END)

graph = builder.compile()