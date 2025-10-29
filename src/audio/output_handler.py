"""
Audio Output Handler - Plays audio through speakers
"""
import pyaudio
import threading
from queue import Queue
import time


class AudioOutputHandler:
    """Handles audio playback through speakers"""
    
    def __init__(self, sample_rate=16000, channels=1):
        """
        Initialize audio output handler
        
        Args:
            sample_rate: Audio sample rate in Hz (default: 16000)
            channels: Number of audio channels (default: 1 for mono)
        """
        self.sample_rate = sample_rate
        self.channels = channels
        self.format = pyaudio.paInt16
        
        self.audio = pyaudio.PyAudio()
        self.stream = None
        self.is_playing = False
        self.audio_queue = Queue()
        self.playback_thread = None
        
    def start(self):
        """Start audio output stream"""
        if self.stream is not None:
            print("⚠️ Audio output already started!")
            return
        
        try:
            self.stream = self.audio.open(
                format=self.format,
                channels=self.channels,
                rate=self.sample_rate,
                output=True
            )
            
            print("🔊 Audio output started")
            
        except Exception as e:
            print(f"❌ Error starting audio output: {e}")
            raise
    
    def stop(self):
        """Stop audio output stream"""
        if self.stream:
            self.stream.stop_stream()
            self.stream.close()
            self.stream = None
            print("🛑 Audio output stopped")
    
    def play(self, audio_data):
        """
        Play audio data immediately
        
        Args:
            audio_data: Raw audio bytes to play
        """
        if not self.stream:
            self.start()
        
        try:
            self.stream.write(audio_data)
        except Exception as e:
            print(f"❌ Error playing audio: {e}")
    
    def play_async(self, audio_data):
        """
        Add audio data to queue for asynchronous playback
        
        Args:
            audio_data: Raw audio bytes to play
        """
        self.audio_queue.put(audio_data)
        
        if not self.is_playing:
            self._start_playback_thread()
    
    def _start_playback_thread(self):
        """Start background thread for audio playback"""
        if self.playback_thread and self.playback_thread.is_alive():
            return
        
        self.is_playing = True
        self.playback_thread = threading.Thread(target=self._playback_worker)
        self.playback_thread.daemon = True
        self.playback_thread.start()
    
    def _playback_worker(self):
        """Background worker that plays queued audio"""
        if not self.stream:
            self.start()
        
        while self.is_playing or not self.audio_queue.empty():
            try:
                audio_data = self.audio_queue.get(timeout=0.5)
                self.stream.write(audio_data)
            except:
                continue
        
        print("✅ Playback queue empty")
    
    def play_stream(self, audio_stream):
        """
        Play audio from a generator/stream
        
        Args:
            audio_stream: Generator yielding audio chunks
        """
        if not self.stream:
            self.start()
        
        try:
            for audio_chunk in audio_stream:
                if audio_chunk:
                    self.stream.write(audio_chunk)
        except Exception as e:
            print(f"❌ Error playing audio stream: {e}")
    
    def wait_until_done(self):
        """Wait until all queued audio is played"""
        while not self.audio_queue.empty():
            time.sleep(0.1)
        
        if self.playback_thread and self.playback_thread.is_alive():
            self.is_playing = False
            self.playback_thread.join()
    
    def clear_queue(self):
        """Clear all pending audio from queue"""
        while not self.audio_queue.empty():
            try:
                self.audio_queue.get_nowait()
            except:
                break
        print("🗑️ Audio queue cleared")
    
    def list_devices(self):
        """List all available audio output devices"""
        print("\n📋 Available Audio Output Devices:")
        print("-" * 60)
        
        info = self.audio.get_host_api_info_by_index(0)
        num_devices = info.get('deviceCount')
        
        for i in range(num_devices):
            device_info = self.audio.get_device_info_by_host_api_device_index(0, i)
            if device_info.get('maxOutputChannels') > 0:
                print(f"Device {i}: {device_info.get('name')}")
                print(f"  - Sample Rate: {int(device_info.get('defaultSampleRate'))} Hz")
                print(f"  - Output Channels: {device_info.get('maxOutputChannels')}")
        
        print("-" * 60 + "\n")
    
    def cleanup(self):
        """Cleanup resources"""
        self.is_playing = False
        self.clear_queue()
        self.stop()
        self.audio.terminate()
        print("✅ Audio output handler cleaned up")


# Example usage and testing
if __name__ == "__main__":
    import numpy as np
    
    print("🔊 Testing Audio Output Handler\n")
    
    handler = AudioOutputHandler(sample_rate=44100)
    
    # List available devices
    handler.list_devices()
    
    # Generate a test tone (440 Hz - A note)
    print("Playing test tone (440 Hz) for 2 seconds...\n")
    
    duration = 2  # seconds
    sample_rate = 44100
    frequency = 440  # Hz
    
    # Generate sine wave
    t = np.linspace(0, duration, int(sample_rate * duration))
    audio_data = np.sin(2 * np.pi * frequency * t)
    
    # Convert to 16-bit PCM
    audio_data = (audio_data * 32767).astype(np.int16)
    audio_bytes = audio_data.tobytes()
    
    # Play the tone
    handler.start()
    handler.play(audio_bytes)
    
    print("✅ Test tone played!")
    
    # Cleanup
    handler.cleanup()
    
    print("\n✅ Test complete!")