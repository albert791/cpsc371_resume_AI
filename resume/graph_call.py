import http.client
import json

from langgraph_sdk import get_client
import asyncio

#the local address the langgraph server is running on
conn = http.client.HTTPConnection("127.0.0.1:2024")


#this works mainly look up langgraoh sdk for deatils
async def testing():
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
    
    test = await client.runs.wait(thread['thread_id'], agent['assistant_id'], input={})
    print(test)
    


asyncio.run(testing())
