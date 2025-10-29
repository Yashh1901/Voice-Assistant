"""
Configuration file for Voice Assistant
Loads environment variables and provides application settings
"""
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration class"""
    
    # Deepgram Configuration (STT + TTS)
    DEEPGRAM_API_KEY = os.getenv('DEEPGRAM_API_KEY')
    DEEPGRAM_VOICE = os.getenv('DEEPGRAM_VOICE', 'aura-asteria-en')
    
    # Gemini Configuration
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # Groq Configuration
    GROQ_API_KEY = os.getenv('GROQ_API_KEY')
    
    # Application Settings
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'gemini')  # 'gemini' or 'groq'
    LANGUAGE = os.getenv('LANGUAGE', 'hi-IN')  # Language code
    
    # Audio Settings
    SAMPLE_RATE = 16000  # 16kHz for Deepgram
    CHUNK_SIZE = 8192    # Audio chunk size
    CHANNELS = 1         # Mono audio
    
    # Conversation Settings
    MAX_HISTORY_LENGTH = 10  # Maximum conversation history to maintain
    
    @classmethod
    def validate(cls):
        """Validate that all required API keys are present"""
        errors = []
        
        if not cls.DEEPGRAM_API_KEY:
            errors.append("DEEPGRAM_API_KEY is missing")
        
        if cls.LLM_PROVIDER == 'gemini' and not cls.GEMINI_API_KEY:
            errors.append("GEMINI_API_KEY is missing")
        
        if cls.LLM_PROVIDER == 'groq' and not cls.GROQ_API_KEY:
            errors.append("GROQ_API_KEY is missing")
        
        if errors:
            error_msg = "\n".join(errors)
            raise ValueError(f"Configuration validation failed:\n{error_msg}")
        
        return True

    @classmethod
    def display(cls):
        """Display current configuration (hiding sensitive keys)"""
        def mask_key(key):
            if key and len(key) > 8:
                return key[:4] + "..." + key[-4:]
            return "Not set"
        
        print("\n" + "="*50)
        print("VOICE ASSISTANT CONFIGURATION")
        print("="*50)
        print(f"LLM Provider: {cls.LLM_PROVIDER}")
        print(f"Language: {cls.LANGUAGE}")
        print(f"Voice: {cls.DEEPGRAM_VOICE}")
        print(f"Deepgram API: {mask_key(cls.DEEPGRAM_API_KEY)}")
        print(f"Gemini API: {mask_key(cls.GEMINI_API_KEY)}")
        print(f"Groq API: {mask_key(cls.GROQ_API_KEY)}")
        # print(f"Azure Speech: {mask_key(cls.AZURE_SPEECH_KEY)}")
        # print(f"Azure Region: {cls.AZURE_SPEECH_REGION}")
        print("="*50 + "\n")