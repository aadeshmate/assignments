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
ALLOWED = {
    "calc_math",
    "read_file",
    "openmeteo_search_locations",
    "openmeteo_get_forecast",
}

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
            if tool.name not in ALLOWED:
                continue
            self.tool_to_server[tool.name]=server_name
            self.ollama_tools.append({
                "type":"function",
                "function" : {
                    "name" : tool.name,
                    "description":f"{server_name}{tool.description}",
                    "parameters": tool.inputSchema
                },
            })


        names = [tool.name for tool in tools_res.tools if tool.name in ALLOWED]
        print(f"Tools from {server_name}: {names}")


    async def execute_tool(self,tool_name:str,arguments:dict)->str:
        server_name=self.tool_to_server.get(tool_name)
        if not server_name:
            return f"Error : Tool not found in regsitry"

        session = self.sessions[server_name]

        result = await session.call_tool(tool_name,arguments)

        print(f"Result : ", result)
        return result.content[0].text


async def run_multi_server_agent():
    registry = MCPToolRegistry()
    async with AsyncExitStack() as exit_stack:
        #connect to local sever
        local_params = StdioServerParameters(
            command="python",
            args=[registry.get_server_path("math_server.py")]
        )
        l_read,l_write = await exit_stack.enter_async_context(stdio_client(local_params))
        local_session = await exit_stack.enter_async_context(ClientSession(l_read,l_write))
        await registry.register_session("LocalMathServer",local_session)
         # Connect to Remote MCP Server (Streamable HTTP)
        http_client = await exit_stack.enter_async_context(
            httpx.AsyncClient(
                timeout=30
            )
        )

        r_read,r_write,_ = await exit_stack.enter_async_context(
            streamable_http_client(
                url="https://open-meteo.caseyjhand.com/mcp",
                http_client=http_client
             )
        )
        remote_session = await exit_stack.enter_async_context(ClientSession(r_read,r_write))
        await registry.register_session("RemoteWeatherServer",remote_session)
        user_prompt = input("Enter your question")
        messages = [
            {
                "role": "system",
                "content": """
                You are an MCP assistant.

                You MUST use the provided tools to answer weather questions.

                # For weather questions:
                # 1. First call openmeteo_search_locations.
                # 2. Find the location requested by the user.
                # 3. Use the returned coordinates.
                # 4. Call openmeteo_get_forecast.
                # 5. Explain the actual returned weather data.

                # Never generate API URLs.
                # Never generate Python code.
                # Never invent API responses.
                # Never use dataframe tools for normal weather questions.

                """
            },
            {
                "role":"user",
                "content":user_prompt
            }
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


if __name__ == "__main__":
    asyncio.run(run_multi_server_agent())



        
