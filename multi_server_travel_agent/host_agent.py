#remote mcp
#Multi server regustry
#STDIO -> LOCAL LLM. --- llama3.2


import asyncio
from contextlib import AsyncExitStack
import ollama
from mcp.client.stdio import stdio_client,StdioServerParameters
from mcp.client.streamable_http import streamable_http_client
from mcp.client.session import ClientSession
from typing import List,Dict
import os
import httpx

# Only these tools are shown to the model. The weather server exposes 11 tools,
# most of them dataframe/DataCanvas ones that small models get lost in.

REMOTE_URL = "http://127.0.0.1:8005/mcp"
SECRET_TOKEN = "travel_secret_999"

class MCPToolRegistry:
    def __init__(self):
        self.sessions:dict[str,ClientSession] = {}
        self.tool_to_server:dict[str,str]={}
        self.ollama_tools:List[Dict] = []

    def get_server_path(self,filename):
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        return os.path.join(BASE_DIR,filename)

    async def register_session(self,server_name:str,session:ClientSession):
        await session.initialize()
        self.sessions[server_name]=session

        tools_res = await session.list_tools()

        

        for tool in tools_res.tools:
            self.tool_to_server[tool.name]=server_name
            self.ollama_tools.append({
                "type":"function",
                "function" : {
                    "name" : tool.name,
                    "description":f"{server_name}{tool.description}",
                    "parameters": tool.inputSchema
                },
            })


        names = [tool.name for tool in tools_res.tools]
        print(f"Tools from {server_name}: {names}")


    async def execute_tool(self,tool_name:str,arguments:dict)->str:
        server_name=self.tool_to_server.get(tool_name)
        if not server_name:
            return f"Error : Tool not found in regsitry"

        session = self.sessions[server_name]

        result = await session.call_tool(tool_name,arguments)

        print(f"Result : ", result)
        return "\n".join(
        item.text for item in result.content
        if hasattr(item, "text")
         )


async def run_multi_server_agent():
    registry = MCPToolRegistry()
    async with AsyncExitStack() as exit_stack:
        #connect to local sever
        BASE_DIR = os.path.dirname(os.path.abspath(__file__))
        local_params = StdioServerParameters(
            command="python",
            args=[registry.get_server_path("local_file_math_server.py")],
            cwd=BASE_DIR
        )
        l_read,l_write = await exit_stack.enter_async_context(stdio_client(local_params))
        local_session = await exit_stack.enter_async_context(ClientSession(l_read,l_write))
        await registry.register_session("LocalMathServer",local_session)
         # Connect to Remote MCP Server (Streamable HTTP)

        http_client = await exit_stack.enter_async_context(
                httpx.AsyncClient(
                    timeout=30,
                    headers={"Authorization": f"Bearer {SECRET_TOKEN}"}
                )
            )
       
       
        r_read,r_write,_ = await exit_stack.enter_async_context(
            streamable_http_client(
                url=REMOTE_URL,
                http_client=http_client,
             )
        )
        remote_session = await exit_stack.enter_async_context(ClientSession(r_read,r_write))
        await registry.register_session("Remote MCP server for Currency exchange",remote_session)
       
        messages = [
            {
                "role": "system",
                "content": (
                    "You are a travel-planning assistant with MCP tools from two servers: "
                    "a local server that reads text files and does arithmetic, and a remote "
                    "server that returns live currency rates.\n\n"
                    "RULES:\n"
                    "1. Only state numbers that a tool returned. Never do mental math and "
                    "never invent a total — always use calculate_expression to add numbers.\n"
                    "2. calculate_expression takes ONLY a plain arithmetic expression made of "
                    "digits and + - * / and parentheses, e.g. '12+34+56'. Do not include "
                    "variable names, words, units, currency symbols, comments, or file names, "
                    "and make sure every '(' is closed.\n"
                    "3. To total the costs, take the amounts you read from the file and put "
                    "them directly into one expression like 'a+b+c' using their actual values.\n"
                    "4. If a tool returns an error, fix the input and call it again. Do NOT give "
                    "a final answer until calculate_expression has succeeded."
                ),
            },
            {
                "role": "user",
                "content": (
                    "Read the file tokyo_trip.txt, add up all the costs to get the "
                    "total in JPY, then get the JPY to INR exchange rate and convert "
                    "the total into INR. Give me the JPY total, the rate, and the INR total."
                ),
            },
        ]
        while True:
            res = ollama.chat(
                model='llama3.2',
                messages=messages,
                tools=registry.ollama_tools
            )
            msg = res['message']
            if msg.get("tool_calls"):
                messages.append(msg)
                for call in msg["tool_calls"]:
                    name = call["function"]["name"]
                    args = call["function"]["arguments"]
                    output = await registry.execute_tool(name,args)
                    messages.append(
                        {
                            "role":"tool",
                            "content":output,
                            "tool_name":name
                        }
                    )
            else:
                print("Final Answer", msg["content"])
                break


def create_sample_trip_file():
    """Write a sample tokyo_trip.txt next to this script for reproducibility."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tokyo_trip.txt")
    content = (
        "Tokyo Trip Budget (in JPY)\n"
        "Hotel: 100000\n"
        "Flights: 10000\n"
        "Food: 30000\n"
        "Local transport: 15000\n"
    )
    with open(path, "w") as f:
        f.write(content)
    print(f"Sample trip file written to {path}")

if __name__ == "__main__":
    create_sample_trip_file()
    asyncio.run(run_multi_server_agent())



        
