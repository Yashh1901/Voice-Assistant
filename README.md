# 🎙️ Real-Time AI Voice Assistant

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![LangChain](https://img.shields.io/badge/LangChain-🦜-green.svg)](https://python.langchain.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-🕸️-orange.svg)](https://langchain-ai.github.io/langgraph/)


A production-ready, real-time conversational AI voice assistant powered by **LangChain** and **LangGraph** for intelligent state management, with **Deepgram** for ultra-fast speech processing.

## 🌟 Features

- 🎤 **Real-Time Speech Recognition** - Deepgram WebSocket streaming for instant transcription
- 🧠 **Intelligent Conversations** - LangGraph state management with conversation history
- 🔊 **Natural Voice Synthesis** - Deepgram Aura TTS with multiple voice options
- 🤖 **Dual LLM Support** - Switch between Google Gemini and Groq for AI responses
- 🔄 **Auto-Reconnect** - Robust error handling with automatic recovery
- 🌍 **Multilingual** - Supports multiple languages including Hindi

## 🏗️ Architecture

```
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│  Microphone │───▶│   Deepgram   │───▶│  LangGraph  │
│             │    │  STT (WSS)   │    │    Agent    │
└─────────────┘    └──────────────┘    └─────────────┘
                                              │
                                              ▼
┌─────────────┐    ┌──────────────┐    ┌─────────────┐
│   Speakers  │◀───│   Deepgram   │◀───│ Gemini/Groq │
│             │    │   TTS API    │    │     LLM     │
└─────────────┘    └──────────────┘    └─────────────┘
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- Microphone and speakers
- API keys (see below)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Yashh1901/Voice-Assistant.git
cd Voice Assistant
```

2. **Create virtual environment**
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure API keys**
```bash
cp .env.example .env
```

Edit `.env` and add your API keys:
```env
DEEPGRAM_API_KEY=your_deepgram_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here
GROQ_API_KEY=your_groq_api_key_here
LLM_PROVIDER=gemini
LANGUAGE=en-US
DEEPGRAM_VOICE=aura-asteria-en
```

5. **Verify setup**
```bash
python test_setup.py
```

6. **Run the assistant**
```bash
python src/main.py
```

## 🔑 Getting API Keys

### Deepgram (Required)
1. Sign up at [deepgram.com](https://deepgram.com)
2. Get API key from dashboard
3. Free tier includes $200 credits

### Google Gemini (Option 1)
1. Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Create API key
3. Free tier available

### Groq (Option 2)
1. Sign up at [console.groq.com](https://console.groq.com)
2. Generate API key
3. Free tier with generous limits

## 📖 Usage

### Basic Commands

```bash
# Start the assistant
python src/main.py

# Say any of these to exit:
"exit", "quit", "bye", "goodbye", "stop"
```

### Example Conversation

```
🎤 You: Hello! What's your name?
🤖 AI: Hi! I'm an AI voice assistant. How can I help you today?

🎤 You: What time is it?
🤖 AI: The current time is 3:45 PM.

🎤 You: Tell me a fun fact
🤖 AI: Honey never spoils! Archaeologists found 3000-year-old honey that's still edible.

🎤 You: Exit
👋 Goodbye! Shutting down...
```

## 🛠️ Project Structure

```
voice-assistant/
├── src/
│   ├── main.py                    # Main application entry point
│   ├── config.py                  # Configuration management
│   │
│   ├── audio/
│   │   ├── input_handler.py      # Microphone input
│   │   └── output_handler.py     # Speaker output
│   │
│   ├── stt/
│   │   └── deepgram_client.py    # Speech-to-Text
│   │
│   ├── tts/
│   │   └── deepgram_client.py    # Text-to-Speech
│   │
│   └── agent/
│       ├── conversation_graph.py  # LangGraph agent
│       └── advanced_agent.py      # Agent with tools
│
├── requirements.txt               # Python dependencies
├── .env.example                   # Environment template
├── test_setup.py                  # Setup verification
└── README.md                      # This file
```

## 🎨 Customization

### Change Voice

Edit `.env`:
```env
# Female voices
DEEPGRAM_VOICE=aura-asteria-en  # Clear and Professional
DEEPGRAM_VOICE=aura-luna-en     # Warm and Friendly
DEEPGRAM_VOICE=aura-stella-en   # Energetic

# Male voices
DEEPGRAM_VOICE=aura-orion-en    # Confident
DEEPGRAM_VOICE=aura-arcas-en    # Warm
DEEPGRAM_VOICE=aura-zeus-en     # Authoritative
```

### Switch LLM Provider

```env
# For faster responses
LLM_PROVIDER=groq

# For more capable responses
LLM_PROVIDER=gemini
```

### Change Language

```env
# Hindi
LANGUAGE=hi-IN

# English
LANGUAGE=en-US

# Spanish
LANGUAGE=es-ES
```

## 🎓 Learning Resources

- [LangChain Documentation](https://python.langchain.com/docs/get_started/introduction)
- [LangGraph Tutorial](https://langchain-ai.github.io/langgraph/tutorials/introduction/)
- [Deepgram Docs](https://developers.deepgram.com/)

---
