"""
Real-Time AI Voice Assistant - Main Application (LangChain + LangGraph)
Integrates STT (Deepgram), LangGraph Agent, and TTS (Deepgram)
"""
import asyncio
import signal
import sys
from config import Config
from audio import AudioInputHandler, AudioOutputHandler
from stt import DeepgramSTTClient
from tts import DeepgramTTSClient
from agent import ConversationGraph
from colorama import Fore, Style, init

# Initialize colorama for colored output
init(autoreset=True)


class VoiceAssistant:
    """Main Voice Assistant with LangGraph orchestration"""
    
    def __init__(self):
        """Initialize all components"""
        print(f"\n{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}🎙️  AI VOICE ASSISTANT (LangChain + LangGraph)")
        print(f"{Fore.CYAN}{'='*60}\n")
        
        # Validate configuration
        try:
            Config.validate()
            Config.display()
        except ValueError as e:
            print(f"{Fore.RED}❌ Configuration Error: {e}")
            sys.exit(1)
        
        # Initialize components
        print(f"{Fore.YELLOW}🔧 Initializing components...\n")
        
        # Audio handlers
        self.audio_input = AudioInputHandler(
            sample_rate=Config.SAMPLE_RATE,
            chunk_size=Config.CHUNK_SIZE,
            channels=Config.CHANNELS
        )
        self.audio_output = AudioOutputHandler(
            sample_rate=Config.SAMPLE_RATE,
            channels=Config.CHANNELS
        )
        
        # Speech-to-Text
        self.stt = DeepgramSTTClient(
            api_key=Config.DEEPGRAM_API_KEY,
            language=Config.LANGUAGE
        )
        
        # Text-to-Speech
        self.tts = DeepgramTTSClient(
            api_key=Config.DEEPGRAM_API_KEY,
            voice=Config.DEEPGRAM_VOICE
        )
        
        # LangGraph Agent
        api_key = Config.GEMINI_API_KEY if Config.LLM_PROVIDER == "gemini" else Config.GROQ_API_KEY
        self.agent = ConversationGraph(
            llm_provider=Config.LLM_PROVIDER,
            api_key=api_key
        )
        
        # State management
        self.is_running = False
        self.current_transcript = ""
        self.processing_response = False
        self.is_speaking = False  # Track if TTS is playing
        self.thread_id = "voice_session_1"
        
        # Setup transcript callback
        self.stt.set_transcript_callback(self.on_transcript)
        
        print(f"{Fore.GREEN}✅ All components initialized!\n")
    
    def on_transcript(self, transcript, is_final):
        """
        Callback when transcript is received from STT
        
        Args:
            transcript: Transcribed text
            is_final: Whether this is a final transcript
        """
        if not transcript or transcript.strip() == "":
            return
        
        if is_final:
            # Normalize transcript for comparison
            normalized_text = transcript.lower().strip().rstrip('.')
            
            print(f"\n{Fore.CYAN}🗣️  You said: {Fore.WHITE}{transcript}")
            
            # Check for exit commands FIRST with normalized text
            exit_commands = ["exit", "quit", "bye", "goodbye", "stop", "alvida", "band karo"]
            if normalized_text in exit_commands:
                print(f"\n{Fore.YELLOW}👋 Goodbye! Shutting down...")
                self.stop()
                return  # Important: Don't process further
            
            # Store transcript
            self.current_transcript = transcript
            
            # Process the final transcript ONLY if not exiting
            if not self.processing_response and self.is_running:
                asyncio.create_task(self.process_user_input(transcript))
        else:
            # Show interim results
            print(f"{Fore.YELLOW}💭 {transcript}", end="\r")
    
    async def process_user_input(self, user_input):
        """
        Process user input through LangGraph agent and generate speech
        
        Args:
            user_input: User's spoken text
        """
        if self.processing_response:
            return
        
        self.processing_response = True
        
        try:
            # Process through LangGraph agent
            print(f"{Fore.MAGENTA}🤖 Agent thinking...")
            response = await self.agent.process_message(user_input, self.thread_id)
            
            print(f"{Fore.GREEN}🤖 Assistant: {Fore.WHITE}{response}\n")
            
            # Set speaking flag
            self.is_speaking = True
            
            # Convert response to speech
            print(f"{Fore.BLUE}🔊 Speaking...")
            audio_data = self.tts.synthesize(response)
            
            if audio_data:
                # Play the audio
                self.audio_output.play(audio_data)
                print(f"{Fore.GREEN}✅ Response delivered!\n")
            else:
                print(f"{Fore.RED}❌ Failed to generate speech\n")
            
            # Clear speaking flag
            self.is_speaking = False
            
        except Exception as e:
            print(f"{Fore.RED}❌ Error processing input: {e}\n")
            self.is_speaking = False
        finally:
            self.processing_response = False
    
    async def run(self):
        """Main run loop"""
        print(f"{Fore.GREEN}🚀 Starting Voice Assistant with LangGraph...\n")
        
        self.is_running = True
        
        try:
            # Start audio input
            self.audio_input.start()
            
            # Connect to Deepgram STT
            connected = await self.stt.connect()
            if not connected:
                print(f"{Fore.RED}❌ Failed to connect to Deepgram STT")
                return
            
            # Start audio output
            self.audio_output.start()
            
            print(f"{Fore.GREEN}{'='*60}")
            print(f"{Fore.GREEN}🎤 VOICE ASSISTANT IS READY!")
            print(f"{Fore.GREEN}{'='*60}")
            print(f"{Fore.CYAN}💡 Powered by LangChain + LangGraph")
            print(f"{Fore.YELLOW}💡 Start speaking... Say 'exit' or 'quit' to stop.\n")
            
            # Stream audio from microphone to Deepgram
            async for audio_chunk in self.audio_input.stream_audio():
                if not self.is_running:
                    print(f"\n{Fore.YELLOW}🛑 Stopping assistant...")
                    break
                
                # Only send audio when not speaking (avoids feedback)
                if audio_chunk and not self.is_speaking:
                    try:
                        await self.stt.send_audio(audio_chunk)
                    except Exception:
                        pass  # Silently handle send errors
                
                await asyncio.sleep(0.01)
        
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}⚠️  Interrupted by user (Ctrl+C)")
        except Exception as e:
            print(f"{Fore.RED}❌ Error in main loop: {e}")
        finally:
            await self.cleanup()
    
    def stop(self):
        """Stop the voice assistant"""
        self.is_running = False
    
    async def cleanup(self):
        """Cleanup all resources"""
        print(f"\n{Fore.YELLOW}🧹 Cleaning up...\n")
        
        # Show conversation history
        try:
            print(f"{Fore.CYAN}📜 Conversation Summary:")
            history = self.agent.get_conversation_history(self.thread_id)
            for i, msg in enumerate(history[-6:]):  # Show last 6 messages
                from langchain_core.messages import HumanMessage, AIMessage
                if isinstance(msg, HumanMessage):
                    print(f"{Fore.CYAN}  You: {msg.content[:80]}")
                elif isinstance(msg, AIMessage):
                    print(f"{Fore.GREEN}  AI: {msg.content[:80]}")
        except Exception as e:
            print(f"{Fore.YELLOW}⚠️ Could not retrieve history: {e}")
        
        # Disconnect STT (with error handling)
        try:
            await self.stt.disconnect()
        except Exception as e:
            print(f"{Fore.YELLOW}⚠️ STT disconnect warning: {e}")
        
        # Stop audio handlers
        try:
            self.audio_input.stop()
            self.audio_output.stop()
        except Exception as e:
            print(f"{Fore.YELLOW}⚠️ Audio stop warning: {e}")
        
        # Cleanup audio handlers
        try:
            self.audio_input.cleanup()
            self.audio_output.cleanup()
        except Exception as e:
            print(f"{Fore.YELLOW}⚠️ Audio cleanup warning: {e}")
        
        print(f"\n{Fore.GREEN}✅ Cleanup complete!")
        print(f"{Fore.CYAN}{'='*60}")
        print(f"{Fore.CYAN}👋 Thank you for using Voice Assistant!")
        print(f"{Fore.CYAN}{'='*60}\n")


async def main():
    """Main entry point"""
    # Create and run assistant
    assistant = VoiceAssistant()
    
    # Handle Ctrl+C gracefully
    loop = asyncio.get_event_loop()
    
    def signal_handler():
        assistant.stop()
    
    # Register signal handlers
    try:
        for sig in (signal.SIGTERM, signal.SIGINT):
            loop.add_signal_handler(sig, signal_handler)
    except NotImplementedError:
        # Windows doesn't support add_signal_handler
        pass
    
    # Run the assistant
    await assistant.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)