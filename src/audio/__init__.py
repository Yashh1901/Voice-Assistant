"""
Audio module for handling microphone input and speaker output
"""
from .input_handler import AudioInputHandler
from .output_handler import AudioOutputHandler

__all__ = ['AudioInputHandler', 'AudioOutputHandler']