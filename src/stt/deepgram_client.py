"""
Deepgram Speech-to-Text Client
Real-time speech recognition using Deepgram WebSocket API
"""
import asyncio
from deepgram import DeepgramClient, DeepgramClientOptions, LiveTranscriptionEvents, LiveOptions
import json


class DeepgramSTTClient:
    """Handles real-time speech-to-text using Deepgram"""
    
    def __init__(self, api_key, language="hi-IN", model="nova-2"):
        """
        Initialize Deepgram STT client
        
        Args:
            api_key: Deepgram API key
            language: Language code (default: hi-IN for Hindi)
            model: Deepgram model (nova-2, nova, base, enhanced, etc.)
        """
        self.api_key = api_key
        self.language = language
        self.model = model
        
        # Initialize Deepgram client
        config = DeepgramClientOptions(api_key=api_key)
        self.client = DeepgramClient("", config)
        
        self.connection = None
        self.is_connected = False
        self.should_reconnect = True
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 3
        
        # Callback for transcription results
        self.on_transcript_callback = None
        self.on_error_callback = None
        
    async def connect(self):
        """Establish WebSocket connection to Deepgram"""
        try:
            # Get live transcription connection
            self.connection = self.client.listen.asyncwebsocket.v("1")
            
            # Configure options with keep_alive
            options = LiveOptions(
                model=self.model,
                language=self.language,
                encoding="linear16",
                sample_rate=16000,
                channels=1,
                punctuate=True,
                interim_results=True,
                endpointing=300,  # ms of silence before finalizing
                smart_format=True,
                utterance_end_ms=1000,
                no_delay=True,  # Reduce latency
            )
            
            # Register event handlers
            self.connection.on(LiveTranscriptionEvents.Transcript, self._on_message)
            self.connection.on(LiveTranscriptionEvents.Error, self._on_error)
            self.connection.on(LiveTranscriptionEvents.Close, self._on_close)
            
            # Start connection with keep_alive
            if await self.connection.start(options):
                self.is_connected = True
                print("🟢 Deepgram STT connected!")
                
                # Start keep-alive task
                asyncio.create_task(self._keep_alive())
                
                return True
            else:
                print("❌ Failed to connect to Deepgram STT")
                return False
                
        except Exception as e:
            print(f"❌ Error connecting to Deepgram: {e}")
            return False
    
    async def disconnect(self):
        """Close WebSocket connection"""
        self.should_reconnect = False  # Prevent auto-reconnect
        if self.connection and self.is_connected:
            try:
                await self.connection.finish()
            except Exception as e:
                print(f"⚠️ Error during disconnect: {e}")
            self.is_connected = False
            print("🔴 Deepgram STT disconnected")
    
    async def send_audio(self, audio_data):
        """
        Send audio data to Deepgram for transcription
        
        Args:
            audio_data: Raw audio bytes (16-bit PCM)
        """
        if self.connection and self.is_connected:
            try:
                await self.connection.send(audio_data)
            except Exception as e:
                if self.is_connected:  # Only log if we expect to be connected
                    pass  # Silently handle send errors during normal operation
    
    async def _on_message(self, *args, **kwargs):
        """Handle incoming transcription results"""
        try:
            result = kwargs.get('result')
            if not result:
                return
            
            # Extract transcript
            transcript = result.channel.alternatives[0].transcript
            
            if not transcript:
                return
            
            # Check if this is a final result
            is_final = result.is_final
            
            # Call user callback if set
            if self.on_transcript_callback:
                self.on_transcript_callback(transcript, is_final)
            
            # Print to console
            if is_final:
                print(f"🗣️ Final: {transcript}")
            else:
                print(f"💭 Interim: {transcript}", end="\r")
                
        except Exception as e:
            print(f"❌ Error processing transcript: {e}")
    
    async def _on_error(self, *args, **kwargs):
        """Handle errors"""
        error = kwargs.get('error')
        error_str = str(error)
        
        # Filter out keep-alive timeout errors (they're expected during pauses)
        if "ConnectionClosed" in error_str and ("1011" in error_str or "1006" in error_str):
            # Silently handle timeout during TTS playback
            pass  # Don't print or reconnect during normal operation
        else:
            print(f"❌ Deepgram STT Error: {error}")
        
        if self.on_error_callback:
            self.on_error_callback(error)
    
    async def _on_close(self, *args, **kwargs):
        """Handle connection close"""
        self.is_connected = False
        print("🔴 Deepgram STT connection closed")
        if self.should_reconnect:
            await self._reconnect()
    
    async def _keep_alive(self):
        """Send keep-alive messages to maintain connection"""
        while self.is_connected:
            try:
                await asyncio.sleep(10)  # Send keep-alive every 5 seconds
                if self.connection and self.is_connected:
                    # Send KeepAlive message (async)
                    await self.connection.keep_alive()
            except Exception as e:
                if self.is_connected:  # Only log if we expect to be connected
                    pass  # Silently handle keep-alive errors
                break
    
    async def _reconnect(self):
        """Auto-reconnect to Deepgram"""
        if not self.should_reconnect:
            return
        
        if self.reconnect_attempts >= self.max_reconnect_attempts:
            print(f"❌ Max reconnect attempts ({self.max_reconnect_attempts}) reached")
            return
        
        self.reconnect_attempts += 1
        print(f"🔄 Attempting to reconnect ({self.reconnect_attempts}/{self.max_reconnect_attempts})...")
        
        await asyncio.sleep(2)  # Wait before reconnecting
        
        try:
            await self.connect()
            if self.is_connected:
                self.reconnect_attempts = 0  # Reset counter on success
                print("✅ Reconnected successfully!")
        except Exception as e:
            print(f"❌ Reconnect failed: {e}")
    
    def set_transcript_callback(self, callback):
        """
        Set callback function for transcripts
        
        Args:
            callback: Function(transcript: str, is_final: bool)
        """
        self.on_transcript_callback = callback
    
    def set_error_callback(self, callback):
        """
        Set callback function for errors
        
        Args:
            callback: Function(error: str)
        """
        self.on_error_callback = callback
    
    async def transcribe_stream(self, audio_stream):
        """
        Transcribe audio from a stream generator
        
        Args:
            audio_stream: Async generator yielding audio chunks
        """
        await self.connect()
        
        try:
            async for audio_chunk in audio_stream:
                if audio_chunk and self.is_connected:
                    await self.send_audio(audio_chunk)
                await asyncio.sleep(0.01)
        except Exception as e:
            print(f"❌ Error in transcribe_stream: {e}")
        finally:
            await self.disconnect()


# Example usage
if __name__ == "__main__":
    import os
    from dotenv import load_dotenv
    
    load_dotenv()
    
    async def test_stt():
        """Test Deepgram STT with dummy data"""
        api_key = os.getenv("DEEPGRAM_API_KEY")
        
        if not api_key:
            print("❌ DEEPGRAM_API_KEY not found in .env")
            return
        
        # Initialize client
        stt = DeepgramSTTClient(api_key, language="en-US")
        
        # Set callback
        def on_transcript(text, is_final):
            status = "FINAL" if is_final else "interim"
            print(f"\n[{status}] Transcript: {text}")
        
        stt.set_transcript_callback(on_transcript)
        
        # Connect
        if await stt.connect():
            print("\n✅ Connected! Send audio data here...")
            print("(In real app, audio would come from microphone)")
            
            # Keep connection alive for testing
            await asyncio.sleep(10)
            
            # Disconnect
            await stt.disconnect()
        else:
            print("❌ Failed to connect")
    
    # Run test
    asyncio.run(test_stt())