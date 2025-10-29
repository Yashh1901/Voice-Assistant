"""
Deepgram Text-to-Speech Client
Convert text to natural speech using Deepgram Aura API
"""
from deepgram import DeepgramClient, SpeakOptions
import io


class DeepgramTTSClient:
    """Handles text-to-speech using Deepgram Aura"""
    
    def __init__(self, api_key, voice="aura-asteria-en", model="aura"):
        """
        Initialize Deepgram TTS client
        
        Args:
            api_key: Deepgram API key
            voice: Voice model (e.g., aura-asteria-en, aura-luna-en)
            model: Base model (default: aura)
        """
        self.api_key = api_key
        self.voice = voice
        self.model = model
        
        # Initialize Deepgram client
        self.client = DeepgramClient(api_key)
        
        print(f"🔊 Deepgram TTS initialized with voice: {voice}")
    
    def synthesize(self, text):
        """
        Convert text to speech
        
        Args:
            text: Text to convert to speech
            
        Returns:
            bytes: Audio data in PCM format
        """
        try:
            # Configure speak options
            options = SpeakOptions(
                model=self.voice,
                encoding="linear16",
                sample_rate=16000,
            )
            
            # Generate speech
            print(f"🎙️ Synthesizing: {text[:50]}...")
            response = self.client.speak.v("1").save(
                "temp_audio.wav",  # Temporary file
                {"text": text},
                options
            )
            
            # Read the audio file
            with open("temp_audio.wav", "rb") as f:
                audio_data = f.read()
            
            # Clean up temp file
            import os
            os.remove("temp_audio.wav")
            
            print(f"✅ Generated {len(audio_data)} bytes of audio")
            return audio_data
            
        except Exception as e:
            print(f"❌ Error synthesizing speech: {e}")
            return None
    
    def synthesize_stream(self, text):
        """
        Convert text to speech and return as stream
        
        Args:
            text: Text to convert to speech
            
        Yields:
            bytes: Audio chunks
        """
        audio_data = self.synthesize(text)
        
        if audio_data:
            # Chunk the audio data
            chunk_size = 8192
            for i in range(0, len(audio_data), chunk_size):
                yield audio_data[i:i + chunk_size]
    
    async def synthesize_async(self, text):
        """
        Async version of synthesize
        
        Args:
            text: Text to convert to speech
            
        Returns:
            bytes: Audio data in PCM format
        """

        return self.synthesize(text)
    
    def get_available_voices(self):
        """
        Get list of available Deepgram Aura voices
        
        Returns:
            dict: Available voices with descriptions
        """
        voices = {
            # English Female Voices
            "aura-asteria-en": "Female, English, Clear and Professional",
            "aura-luna-en": "Female, English, Warm and Friendly",
            "aura-stella-en": "Female, English, Energetic and Upbeat",
            "aura-athena-en": "Female, English, Clear and Articulate",
            "aura-hera-en": "Female, English, Professional and Authoritative",
            
            # English Male Voices
            "aura-orion-en": "Male, English, Confident and Clear",
            "aura-arcas-en": "Male, English, Warm and Friendly",
            "aura-perseus-en": "Male, English, Energetic and Dynamic",
            "aura-angus-en": "Male, English, Irish Accent",
            "aura-orpheus-en": "Male, English, Storytelling Voice",
            "aura-helios-en": "Male, English, Upbeat and Enthusiastic",
            "aura-zeus-en": "Male, English, Deep and Authoritative",
        }
        
        return voices
    
    def list_voices(self):
        """Print all available voices"""
        voices = self.get_available_voices()
        
        print("\n🎤 Available Deepgram Aura Voices:")
        print("=" * 60)
        
        for voice_id, description in voices.items():
            print(f"  {voice_id}")
            print(f"    → {description}\n")
        
        print("=" * 60)


# Example usage
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    def test_tts():
        """Test Deepgram TTS"""
        api_key = os.getenv("DEEPGRAM_API_KEY")
        
        if not api_key:
            print("❌ DEEPGRAM_API_KEY not found in .env")
            return
        
        # Initialize client
        tts = DeepgramTTSClient(api_key, voice="aura-asteria-en")
        
        # List available voices
        tts.list_voices()
        
        # Test synthesis
        test_text = "Hello! This is a test of Deepgram text to speech. It sounds pretty natural, doesn't it?"
        
        print(f"\n🎙️ Testing TTS with text: '{test_text}'\n")
        
        audio = tts.synthesize(test_text)
        
        if audio:
            print(f"✅ Successfully generated {len(audio)} bytes of audio!")
            print("💡 In real app, this audio would be played through speakers")
        else:
            print("❌ Failed to generate audio")
    
    # Run test
    test_tts()