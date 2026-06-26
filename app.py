import asyncio
import streamlit as st
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

# Streamlit page layout configurations
st.set_page_config(page_title="MCP Client Playground", layout="wide")
st.title("🤖 Model Context Protocol Client GUI")

# Initialize chat and tool states 
if "messages" not in st.session_state:
    st.session_state.messages = []
if "discovered_tools" not in st.session_state:
    st.session_state.discovered_tools = []

# Define standard connection rules for an active server process
server_params = StdioServerParameters(
    command="uv",
    args=["run", "db-server"],
    cwd=r"d:\1_AI\mcp_servers\db_server",  # run uv inside the server's own project
    env=None
)

async def fetch_tools_and_query(user_prompt):
    """Orchestrates standard IO client lifecycle dynamically per prompt loop."""
    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            # 1. Standard Protocol Handshake Initialization
            await session.initialize()
            
            # 2. Query Available System Tools Capabilities
            tools_response = await session.list_tools()
            st.session_state.discovered_tools = tools_response.tools
            
            # 3. Request Action Event Resolution (Proxying tool calls)
            # In production, pass st.session_state.messages to your LLM framework here
            # For demonstration, we explicitly force a call to a target tool if matched
            if "calculate" in user_prompt.lower():
                response = await session.call_tool("calculate_sum", arguments={"a": 5, "b": 10})
                return f"Tool Execution Result: {response.content[0].text}"
            
            return "Prompt registered. (Integrate Anthropic/OpenAI SDK here to process tool calls automatically)."

# --- Sidebar UI: Lists Discovered Tools ---
with st.sidebar:
    st.header("Connected Server Details")
    if st.button("Fetch & Refresh Tools"):
        asyncio.run(fetch_tools_and_query(""))
    
    st.subheader("Available Tools Matrix")
    for tool in st.session_state.discovered_tools:
        st.markdown(f"**🔧 {tool.name}**")
        st.caption(tool.description)

# --- Main UI Area: Chat Screen Layout ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask your MCP server to execute something..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Awaiting protocol translation layer response..."):
            reply = asyncio.run(fetch_tools_and_query(prompt))
            st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
