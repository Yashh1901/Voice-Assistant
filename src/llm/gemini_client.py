"""
Google Gemini LLM Client
Uses the new google-genai SDK (v1.46.0+)
"""
from google import genai
from google.genai import types


class GeminiClient:
    """Handles conversation with Google Gemini AI"""
    
    def __init__(self, api_key, model="gemini-2.0-flash-exp", system_prompt=None):
        """
        Initialize Gemini client
        
        Args:
            api_key: Google AI API key
            model: Model name (gemini-2.0-flash-exp, gemini-1.5-pro, etc.)
            system_prompt: System instructions for the AI
        """
        self.api_key = api_key
        self.model_name = model
        
        # Initialize client
        self.client = genai.Client(api_key=api_key)
        
        # Default system prompt
        if system_prompt is None:
            system_prompt = """You are a helpful voice assistant. 
            Keep responses concise and conversational (2-3 sentences max).
            Speak naturally as if talking to a friend.
            Be friendly, helpful, and engaging."""
        
        self.system_prompt = system_prompt
        
        # Conversation history
        self.history = []
        
        print(f"🤖 Gemini initialized with model: {model}")
    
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
                "parts": [{"text": user_message}]
            })
            
            print(f"💭 User: {user_message}")
            
            # Generate response
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=self.history,
                config=types.GenerateContentConfig(
                    system_instruction=self.system_prompt,
                    temperature=0.7,
                    max_output_tokens=150,  # Keep responses short
                )
            )
            
            # Extract response text
            response_text = response.text
            
            # Add assistant response to history
            self.history.append({
                "role": "model",
                "parts": [{"text": response_text}]
            })
            
            print(f"🤖 Assistant: {response_text}")
            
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
        """Clear conversation history"""
        self.history = []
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
        print("✅ System prompt updated")


# Example usage
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    def test_gemini():
        """Test Gemini client"""
        api_key = os.getenv("GEMINI_API_KEY")
        
        if not api_key:
            print("❌ GEMINI_API_KEY not found in .env")
            return
        
        # Initialize client
        gemini = GeminiClient(api_key)
        
        # Test conversation
        print("\n🤖 Testing Gemini Chat\n")
        print("=" * 60)
        
        test_messages = [
            "Hello! What's your name?",
            "What can you help me with?",
            "Tell me a fun fact about AI"
        ]
        
        for msg in test_messages:
            print(f"\n👤 User: {msg}")
            response = gemini.generate_response(msg)
            print(f"🤖 Gemini: {response}")
            print("-" * 60)
        
        print("\n✅ Test complete!")
    
    # Run test
    test_gemini()