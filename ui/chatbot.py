# ui/chatbot.py
import gradio as gr
from agent.graph import graph
import json

user_profile = json.load(open("data/user_profile.json"))

def chat(message, history):
    state = {
        "user_message": message,
        "user_profile": user_profile,
        "messages": history,
        "intent": "",
        "job_listings": [],
        "selected_job": None,
        "generated_resume": None,
        "approved": False
    }
    result = graph.invoke(state)

    # Format response based on what happened
    if result.get("job_listings"):
        jobs = result["job_listings"][:5]
        reply = "Here are some jobs I found:\n\n"
        reply += "\n".join([f"**{j['title']}** at {j['company']}" for j in jobs])
    elif result.get("generated_resume"):
        reply = f"Here's your tailored resume:\n\n```\n{result['generated_resume']}\n```"
    else:
        reply = "I can search for jobs, generate a tailored resume, or submit applications. What would you like to do?"

    return reply

gr.ChatInterface(chat, title="Job Application Assistant").launch()