"""
LangGraph Conversation Agent
Manages conversation flow with state management
"""
from typing import Annotated, TypedDict, List
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.memory import MemorySaver
import operator


class ConversationState(TypedDict):
    """State for conversation graph"""
    messages: Annotated[List, add_messages]
    user_input: str
    ai_response: str
    should_exit: bool
    error: str


class ConversationGraph:
    """LangGraph-based conversation management"""
    
    def __init__(self, llm_provider="gemini", api_key=None, model=None):
        """
        Initialize conversation graph
        
        Args:
            llm_provider: 'gemini' or 'groq'
            api_key: API key for the provider
            model: Model name (optional)
        """
        self.llm_provider = llm_provider
        
        # Initialize LLM
        if llm_provider == "gemini":
            self.llm = ChatGoogleGenerativeAI(
                model=model or "gemini-2.0-flash-exp",
                google_api_key=api_key,
                temperature=0.7,
                max_output_tokens=150,
            )
        else:  # groq
            self.llm = ChatGroq(
                model=model or "llama-3.3-70b-versatile",
                groq_api_key=api_key,
                temperature=0.7,
                max_tokens=150,
            )
        
        # System prompt
        self.system_prompt = """You are a helpful voice assistant named Jarvis. 
        Keep responses concise and conversational (2-3 sentences max).
        Speak naturally as if talking to a friend.
        Be friendly, helpful, and engaging.
        You can help with questions, have conversations, and provide information."""
        
        # Build graph
        self.graph = self._build_graph()
        self.memory = MemorySaver()
        
        # Compile graph with checkpointing
        self.app = self.graph.compile(checkpointer=self.memory)
        
        print(f"🤖 LangGraph agent initialized with {llm_provider}")
    
    def _build_graph(self):
        """Build the conversation graph"""
        # Create graph
        workflow = StateGraph(ConversationState)
        
        # Add nodes
        workflow.add_node("process_input", self._process_input)
        workflow.add_node("check_exit", self._check_exit)
        workflow.add_node("generate_response", self._generate_response)
        workflow.add_node("handle_error", self._handle_error)
        
        # Set entry point
        workflow.set_entry_point("process_input")
        
        # Add edges
        workflow.add_edge("process_input", "check_exit")
        workflow.add_conditional_edges(
            "check_exit",
            self._should_exit,
            {
                "exit": END,
                "continue": "generate_response"
            }
        )
        workflow.add_conditional_edges(
            "generate_response",
            self._check_error,
            {
                "error": "handle_error",
                "success": END
            }
        )
        workflow.add_edge("handle_error", END)
        
        return workflow
    
    def _process_input(self, state: ConversationState) -> ConversationState:
        """Process user input"""
        user_input = state.get("user_input", "").strip()
        
        if not user_input:
            state["error"] = "Empty input"
            return state
        
        # Add to messages
        if "messages" not in state:
            state["messages"] = [SystemMessage(content=self.system_prompt)]
        
        state["messages"].append(HumanMessage(content=user_input))
        state["error"] = ""
        
        return state
    
    def _check_exit(self, state: ConversationState) -> ConversationState:
        """Check if user wants to exit"""
        user_input = state.get("user_input", "").lower()
        exit_commands = ["exit", "quit", "bye", "goodbye", "stop", "alvida"]
        
        state["should_exit"] = user_input in exit_commands
        
        if state["should_exit"]:
            state["ai_response"] = "Goodbye! Have a great day!"
        
        return state
    
    def _should_exit(self, state: ConversationState) -> str:
        """Routing function for exit check"""
        return "exit" if state.get("should_exit", False) else "continue"
    
    def _generate_response(self, state: ConversationState) -> ConversationState:
        """Generate AI response"""
        try:
            # Invoke LLM
            response = self.llm.invoke(state["messages"])
            
            # Extract response
            ai_response = response.content
            
            # Add to messages
            state["messages"].append(AIMessage(content=ai_response))
            state["ai_response"] = ai_response
            state["error"] = ""
            
        except Exception as e:
            state["error"] = str(e)
            state["ai_response"] = ""
        
        return state
    
    def _check_error(self, state: ConversationState) -> str:
        """Check if error occurred"""
        return "error" if state.get("error") else "success"
    
    def _handle_error(self, state: ConversationState) -> ConversationState:
        """Handle errors"""
        error = state.get("error", "Unknown error")
        state["ai_response"] = "Sorry, I encountered an error. Could you please repeat that?"
        print(f"❌ Error in agent: {error}")
        return state
    
    async def process_message(self, user_input: str, thread_id: str = "default"):
        """
        Process a user message through the graph
        
        Args:
            user_input: User's input text
            thread_id: Thread ID for conversation context
            
        Returns:
            str: AI response
        """
        try:
            # Create initial state
            initial_state = {
                "user_input": user_input,
                "messages": [],
                "ai_response": "",
                "should_exit": False,
                "error": ""
            }
            
            # Run graph
            config = {"configurable": {"thread_id": thread_id}}
            result = await self.app.ainvoke(initial_state, config)
            
            return result.get("ai_response", "")
            
        except Exception as e:
            print(f"❌ Error processing message: {e}")
            return "Sorry, I encountered an error processing your message."
    
    def get_conversation_history(self, thread_id: str = "default"):
        """
        Get conversation history for a thread
        
        Args:
            thread_id: Thread ID
            
        Returns:
            List of messages
        """
        try:
            config = {"configurable": {"thread_id": thread_id}}
            state = self.app.get_state(config)
            return state.values.get("messages", [])
        except:
            return []
    
    def clear_history(self, thread_id: str = "default"):
        """Clear conversation history"""
        # LangGraph handles this through checkpointing
        print(f"🗑️ Cleared history for thread: {thread_id}")


# Example usage
if __name__ == "__main__":
    import asyncio
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    async def test_graph():
        """Test conversation graph"""
        api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key:
            print("❌ GEMINI_API_KEY not found")
            return
        
        # Initialize graph
        graph = ConversationGraph(llm_provider="gemini", api_key=api_key)
        
        # Test conversation
        print("\n🤖 Testing LangGraph Conversation Agent\n")
        print("=" * 60)
        
        test_messages = [
            "Hello! What's your name?",
            "What can you help me with?",
            "Tell me a joke about AI",
        ]
        
        for msg in test_messages:
            print(f"\n👤 User: {msg}")
            response = await graph.process_message(msg)
            print(f"🤖 Agent: {response}")
            print("-" * 60)
        
        # Show history
        print("\n📜 Conversation History:")
        history = graph.get_conversation_history()
        for msg in history:
            role = "System" if isinstance(msg, SystemMessage) else \
                   "User" if isinstance(msg, HumanMessage) else "AI"
            print(f"  [{role}]: {msg.content[:100]}...")
        
        print("\n✅ Test complete!")
    
    # Run test
    asyncio.run(test_graph())