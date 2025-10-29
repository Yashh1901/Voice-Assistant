"""
Advanced LangGraph Agent with Tools
Demonstrates tool calling, web search, and multi-step reasoning
"""
from typing import Annotated, TypedDict, List, Literal
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
import datetime
import random


# Define tools that the agent can use
@tool
def get_current_time() -> str:
    """Get the current time and date."""
    now = datetime.datetime.now()
    return now.strftime("%Y-%m-%d %H:%M:%S")


@tool
def calculate(expression: str) -> str:
    """
    Calculate a mathematical expression.
    
    Args:
        expression: A mathematical expression to evaluate (e.g., "2 + 2", "10 * 5")
    """
    try:
        # Safe evaluation of mathematical expressions
        result = eval(expression, {"__builtins__": {}})
        return f"The result is: {result}"
    except Exception as e:
        return f"Error calculating: {str(e)}"


@tool
def get_random_fact() -> str:
    """Get a random interesting fact."""
    facts = [
        "Honey never spoils. Archaeologists have found 3000-year-old honey in Egyptian tombs that's still edible.",
        "A single cloud can weigh more than 1 million pounds.",
        "Octopuses have three hearts and blue blood.",
        "Bananas are berries, but strawberries aren't.",
        "The Earth's core is as hot as the surface of the sun.",
        "There are more stars in the universe than grains of sand on all Earth's beaches.",
        "Water can boil and freeze at the same time in a process called the triple point.",
        "A day on Venus is longer than its year."
    ]
    return random.choice(facts)


@tool
def get_weather_info(location: str) -> str:
    """
    Get weather information for a location.
    Note: This is a mock tool for demonstration.
    
    Args:
        location: The city or location to get weather for
    """
    # Mock weather data
    weather_conditions = ["Sunny", "Cloudy", "Rainy", "Partly Cloudy"]
    temp = random.randint(15, 35)
    condition = random.choice(weather_conditions)
    
    return f"Weather in {location}: {condition}, Temperature: {temp}°C"


class AgentState(TypedDict):
    """State for the agent with tool calling"""
    messages: Annotated[List, add_messages]
    user_input: str
    ai_response: str
    should_exit: bool


class AdvancedAgent:
    """Advanced LangGraph Agent with tool calling capabilities"""
    
    def __init__(self, llm_provider="gemini", api_key=None):
        """
        Initialize advanced agent
        
        Args:
            llm_provider: 'gemini' or 'groq'
            api_key: API key for the provider
        """
        self.llm_provider = llm_provider
        
        # Define available tools
        self.tools = [
            get_current_time,
            calculate,
            get_random_fact,
            get_weather_info
        ]
        
        # Initialize LLM with tools
        if llm_provider == "gemini":
            self.llm = ChatGoogleGenerativeAI(
                model="gemini-2.0-flash-exp",
                google_api_key=api_key,
                temperature=0.7,
            ).bind_tools(self.tools)
        else:  # groq
            self.llm = ChatGroq(
                model="llama-3.3-70b-versatile",
                groq_api_key=api_key,
                temperature=0.7,
            ).bind_tools(self.tools)
        
        # System prompt
        self.system_prompt = """You are Jarvis, an advanced AI voice assistant with access to tools.

You can help with:
- Getting current time and date
- Performing calculations
- Sharing interesting facts
- Weather information (mock data)

When a user asks for something you have a tool for, use that tool.
Keep responses conversational and friendly.
If you use a tool, explain what you found in a natural way."""
        
        # Build graph
        self.graph = self._build_graph()
        self.memory = MemorySaver()
        
        # Compile graph
        self.app = self.graph.compile(checkpointer=self.memory)
        
        print(f"🤖 Advanced LangGraph agent with tools initialized ({llm_provider})")
        print(f"🔧 Available tools: {[tool.name for tool in self.tools]}")
    
    def _build_graph(self):
        """Build the agent graph with tool calling"""
        # Create graph
        workflow = StateGraph(AgentState)
        
        # Create tool node
        tool_node = ToolNode(self.tools)
        
        # Add nodes
        workflow.add_node("agent", self._call_model)
        workflow.add_node("tools", tool_node)
        
        # Set entry point
        workflow.set_entry_point("agent")
        
        # Add conditional edges
        workflow.add_conditional_edges(
            "agent",
            self._should_continue,
            {
                "tools": "tools",
                "end": END
            }
        )
        
        # After tools, go back to agent
        workflow.add_edge("tools", "agent")
        
        return workflow
    
    def _call_model(self, state: AgentState) -> AgentState:
        """Call the LLM model"""
        messages = state.get("messages", [])
        
        # Add system message if not present
        if not messages or not isinstance(messages[0], SystemMessage):
            messages = [SystemMessage(content=self.system_prompt)] + messages
        
        # Call LLM
        response = self.llm.invoke(messages)
        
        return {"messages": [response]}
    
    def _should_continue(self, state: AgentState) -> Literal["tools", "end"]:
        """Determine if we should use tools or end"""
        messages = state.get("messages", [])
        last_message = messages[-1]
        
        # If there are tool calls, continue to tools
        if hasattr(last_message, "tool_calls") and last_message.tool_calls:
            return "tools"
        
        # Otherwise, end
        return "end"
    
    async def process_message(self, user_input: str, thread_id: str = "default"):
        """
        Process a user message
        
        Args:
            user_input: User's input text
            thread_id: Thread ID for conversation context
            
        Returns:
            str: AI response
        """
        try:
            # Create config
            config = {"configurable": {"thread_id": thread_id}}
            
            # Add user message
            result = await self.app.ainvoke(
                {"messages": [HumanMessage(content=user_input)]},
                config
            )
            
            # Extract final response
            messages = result.get("messages", [])
            if messages:
                last_message = messages[-1]
                if isinstance(last_message, AIMessage):
                    return last_message.content
            
            return "I couldn't process that. Could you try again?"
            
        except Exception as e:
            print(f"❌ Error processing message: {e}")
            return "Sorry, I encountered an error."
    
    def get_conversation_history(self, thread_id: str = "default"):
        """Get conversation history"""
        try:
            config = {"configurable": {"thread_id": thread_id}}
            state = self.app.get_state(config)
            return state.values.get("messages", [])
        except:
            return []


# Example usage
if __name__ == "__main__":
    import asyncio
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    async def test_advanced_agent():
        """Test advanced agent with tools"""
        api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key:
            print("❌ GEMINI_API_KEY not found")
            return
        
        # Initialize agent
        agent = AdvancedAgent(llm_provider="gemini", api_key=api_key)
        
        # Test with tool-requiring queries
        print("\n🤖 Testing Advanced Agent with Tools\n")
        print("=" * 60)
        
        test_queries = [
            "What time is it?",
            "Calculate 25 * 4 + 10",
            "Tell me an interesting fact",
            "What's the weather like in Mumbai?",
        ]
        
        for query in test_queries:
            print(f"\n👤 User: {query}")
            response = await agent.process_message(query)
            print(f"🤖 Agent: {response}")
            print("-" * 60)
        
        print("\n✅ Test complete!")
    
    # Run test
    asyncio.run(test_advanced_agent())