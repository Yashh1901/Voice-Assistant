"""
Groq LLM Client
Ultra-fast inference with Groq
"""
from groq import Groq


class GroqClient:
    """Handles conversation with Groq AI"""
    
    def __init__(self, api_key, model="llama-3.3-70b-versatile", system_prompt=None):
        """
        Initialize Groq client
        
        Args:
            api_key: Groq API key
            model: Model name (llama-3.3-70b-versatile, mixtral-8x7b-32768, etc.)
            system_prompt: System instructions for the AI
        """
        self.api_key = api_key
        self.model_name = model
        
        # Initialize client
        self.client = Groq(api_key=api_key)
        
        # Default system prompt
        if system_prompt is None:
            system_prompt = """You are a helpful voice assistant. 
            Keep responses concise and conversational (2-3 sentences max).
            Speak naturally as if talking to a friend.
            Be friendly, helpful, and engaging."""
        
        self.system_prompt = system_prompt
        
        # Conversation history
        self.history = [
            {"role": "system", "content": system_prompt}
        ]
        
        print(f"🚀 Groq initialized with model: {model}")
    
    def generate_response(self, user_message):
        """
        Generate AI response for user message
        
        Args:
            user_message: User's input text
            
        Returns:
            str: AI generated response
        """
        try:
            # Add user message to history
            self.history.append({
                "role": "user",
                "content": user_message
            })
            
            print(f"💭 User: {user_message}")
            
            # Generate response
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=self.history,
                temperature=0.7,
                max_tokens=150,  # Keep responses short
                top_p=1,
            )
            
            # Extract response text
            response_text = response.choices[0].message.content
            
            # Add assistant response to history
            self.history.append({
                "role": "assistant",
                "content": response_text
            })
            
            print(f"🚀 Assistant: {response_text}")
            
            return response_text
            
        except Exception as e:
            print(f"❌ Error generating response: {e}")
            return "Sorry, I encountered an error. Could you please repeat that?"
    
    async def generate_response_async(self, user_message):
        """
        Async version of generate_response
        
        Args:
            user_message: User's input text
            
        Returns:
            str: AI generated response
        """
        # For now, using sync version
        return self.generate_response(user_message)
    
    def clear_history(self):
        """Clear conversation history (keep system prompt)"""
        self.history = [
            {"role": "system", "content": self.system_prompt}
        ]
        print("🗑️ Conversation history cleared")
    
    def get_history(self):
        """Get conversation history"""
        return self.history
    
    def set_system_prompt(self, prompt):
        """
        Update system prompt
        
        Args:
            prompt: New system prompt
        """
        self.system_prompt = prompt
        self.history[0] = {"role": "system", "content": prompt}
        print("✅ System prompt updated")
    
    def get_available_models(self):
        """
        Get list of available Groq models
        
        Returns:
            dict: Available models with descriptions
        """
        models = {
            "llama-3.3-70b-versatile": "Meta Llama 3.3 70B - Most capable, versatile",
            "llama-3.1-8b-instant": "Meta Llama 3.1 8B - Fast, efficient",
            "mixtral-8x7b-32768": "Mixtral 8x7B - Great for coding",
            "gemma2-9b-it": "Google Gemma 2 9B - Instruction tuned",
        }
        return models


# Example usage
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    def test_groq():
        """Test Groq client"""
        api_key = os.getenv("GROQ_API_KEY")
        
        if not api_key:
            print("❌ GROQ_API_KEY not found in .env")
            return
        
        # Initialize client
        groq = GroqClient(api_key)
        
        # Show available models
        print("\n📋 Available Groq Models:")
        for model, desc in groq.get_available_models().items():
            print(f"  • {model}: {desc}")
        
        # Test conversation
        print("\n🚀 Testing Groq Chat\n")
        print("=" * 60)
        
        test_messages = [
            "Hello! What's your name?",
            "What can you help me with?",
            "Tell me a fun fact about space"
        ]
        
        for msg in test_messages:
            print(f"\n👤 User: {msg}")
            response = groq.generate_response(msg)
            print(f"🚀 Groq: {response}")
            print("-" * 60)
        
        print("\n✅ Test complete!")
    
    # Run test
    test_groq()