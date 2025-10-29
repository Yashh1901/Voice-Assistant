"""
Audio Input Handler - Captures audio from microphone
"""
import pyaudio
import asyncio
import threading
from queue import Queue
import numpy as np


class AudioInputHandler:
    """Handles microphone audio input and streaming"""
    
    def __init__(self, sample_rate=16000, chunk_size=8192, channels=1):
        """
        Initialize audio input handler
        
        Args:
            sample_rate: Audio sample rate in Hz (default: 16000)
            chunk_size: Number of frames per buffer (default: 8192)
            channels: Number of audio channels (default: 1 for mono)
        """
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.channels = channels
        self.format = pyaudio.paInt16
        
        self.audio = pyaudio.PyAudio()
        self.stream = None
        self.is_running = False
        self.audio_queue = Queue()
        
        # Voice Activity Detection parameters
        self.silence_threshold = 500  # RMS threshold for silence
        self.silence_duration = 0  # Track silence duration
        
    def start(self):
        """Start capturing audio from microphone"""
        if self.is_running:
            print("⚠️ Audio input already running!")
            return
        
        try:
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                input=True,
                frames_per_buffer=self.chunk_size,
                stream_callback=self._audio_callback
            )
            
            self.is_running = True
            self.stream.start_stream()
            print("🎤 Microphone started - Listening...")
            
        except Exception as e:
            print(f"❌ Error starting microphone: {e}")
            raise
    
    def stop(self):
        """Stop capturing audio"""
        if not self.is_running:
            return
        
        self.is_running = False
        
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
        
        print("🛑 Microphone stopped")
    
    def _audio_callback(self, in_data, frame_count, time_info, status):
        """
        Callback function for PyAudio stream
        Called automatically when audio data is available
        """
        if self.is_running:
            self.audio_queue.put(in_data)
        
        return (None, pyaudio.paContinue)
    
    def get_audio_chunk(self, timeout=1):
        """
        Get next audio chunk from queue
        
        Args:
            timeout: Maximum time to wait for audio chunk
            
        Returns:
            bytes: Audio data chunk or None if timeout
        """
        try:
            return self.audio_queue.get(timeout=timeout)
        except:
            return None
    
    async def stream_audio(self):
        """
        Async generator that yields audio chunks
        Useful for WebSocket streaming to Deepgram
        """
        while self.is_running:
            chunk = self.get_audio_chunk(timeout=0.1)
            if chunk:
                yield chunk
            else:
                await asyncio.sleep(0.01)
    
    def calculate_rms(self, audio_data):
        """
        Calculate RMS (Root Mean Square) for voice activity detection
        
        Args:
            audio_data: Raw audio bytes
            
        Returns:
            float: RMS value
        """
        audio_array = np.frombuffer(audio_data, dtype=np.int16)
        rms = np.sqrt(np.mean(audio_array**2))
        return rms
    
    def is_speech(self, audio_data):
        """
        Simple voice activity detection
        
        Args:
            audio_data: Raw audio bytes
            
        Returns:
            bool: True if speech detected, False if silence
        """
        rms = self.calculate_rms(audio_data)
        return rms > self.silence_threshold
    
    def list_devices(self):
        """List all available audio input devices"""
        print("\n📋 Available Audio Input Devices:")
        print("-" * 60)
        
        info = self.audio.get_host_api_info_by_index(0)
        num_devices = info.get('deviceCount')
        
        for i in range(num_devices):
            device_info = self.audio.get_device_info_by_host_api_device_index(0, i)
            if device_info.get('maxInputChannels') > 0:
                print(f"Device {i}: {device_info.get('name')}")
                print(f"  - Sample Rate: {int(device_info.get('defaultSampleRate'))} Hz")
                print(f"  - Input Channels: {device_info.get('maxInputChannels')}")
        
        print("-" * 60 + "\n")
    
    def cleanup(self):
        """Cleanup resources"""
        self.stop()
        self.audio.terminate()
        print("✅ Audio input handler cleaned up")


# Example usage and testing
if __name__ == "__main__":
    import time
    
    print("🎤 Testing Audio Input Handler\n")
    
    handler = AudioInputHandler()
    
    # List available devices
    handler.list_devices()
    
    # Start capturing
    handler.start()
    
    print("Recording for 5 seconds...\n")
    
    # Capture audio for 5 seconds
    start_time = time.time()
    chunk_count = 0
    
    while time.time() - start_time < 5:
        chunk = handler.get_audio_chunk()
        if chunk:
            chunk_count += 1
            is_speaking = handler.is_speech(chunk)
            status = "🗣️ SPEECH" if is_speaking else "🤫 SILENCE"
            print(f"Chunk {chunk_count}: {len(chunk)} bytes - {status}")
    
    # Stop and cleanup
    handler.stop()
    handler.cleanup()
    
    print(f"\n✅ Test complete! Captured {chunk_count} audio chunks")