# resume/generator.py
from langchain_openai import ChatOpenAI
from resume.vectorstore import build_vectorstore

def generate_resume(job: dict, profile: dict) -> str:
    vectorstore = build_vectorstore(profile)
    
    # RAG: retrieve only the relevant parts of the user's background
    relevant_chunks = vectorstore.similarity_search(
        query=job['description'], k=8
    )
    context = "\n".join([doc.page_content for doc in relevant_chunks])

    llm = ChatOpenAI(model="gpt-4o")
    prompt = f"""
    Job title: {job['title']}
    Job description: {job['description']}

    Relevant candidate background:
    {context}

    Write a tailored, ATS-optimized resume for this job. 
    Use only information present in the candidate background — do not invent anything.
    Format as clean plain text with standard resume sections.
    """
    response = llm.invoke(prompt)
    return response.content