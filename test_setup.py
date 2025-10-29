"""
Setup Verification Script
Tests all components before running the main application
"""
import os
import sys
from dotenv import load_dotenv
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)

def print_header(text):
    """Print formatted header"""
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"{Fore.CYAN}{text}")
    print(f"{Fore.CYAN}{'='*60}\n")

def print_success(text):
    """Print success message"""
    print(f"{Fore.GREEN}✅ {text}")

def print_error(text):
    """Print error message"""
    print(f"{Fore.RED}❌ {text}")

def print_warning(text):
    """Print warning message"""
    print(f"{Fore.YELLOW}⚠️  {text}")

def check_python_version():
    """Check if Python version is 3.10+"""
    print_header("Checking Python Version")
    version = sys.version_info
    if version.major >= 3 and version.minor >= 10:
        print_success(f"Python {version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print_error(f"Python {version.major}.{version.minor} detected. Required: 3.10+")
        return False

def check_dependencies():
    """Check if all required packages are installed"""
    print_header("Checking Dependencies")
    
    required_packages = [
        ("python-dotenv", "dotenv"),
        ("deepgram-sdk", "deepgram"),
        ("langchain", "langchain"),
        ("langchain-google-genai", "langchain_google_genai"),
        ("langchain-groq", "langchain_groq"),
        ("langgraph", "langgraph"),
        ("langchain-core", "langchain_core"),
        ("pyaudio", "pyaudio"),
        ("numpy", "numpy"),
        ("aiohttp", "aiohttp"),
        ("websockets", "websockets"),
        ("colorama", "colorama"),
        ("pydantic", "pydantic"),
    ]
    
    missing = []
    
    for display_name, import_name in required_packages:
        try:
            __import__(import_name)
            print_success(f"{display_name}")
        except ImportError:
            print_error(f"{display_name} - NOT INSTALLED")
            missing.append(display_name)
    
    if missing:
        print(f"\n{Fore.YELLOW}Install missing packages with:")
        print(f"{Fore.WHITE}pip install -r requirements.txt\n")
        return False
    
    return True

def check_env_file():
    """Check if .env file exists"""
    print_header("Checking Environment File")
    
    if not os.path.exists(".env"):
        print_error(".env file not found!")
        print(f"\n{Fore.YELLOW}Create .env file:")
        print(f"{Fore.WHITE}cp .env.example .env")
        print(f"{Fore.YELLOW}Then add your API keys\n")
        return False
    
    print_success(".env file found")
    return True

def check_api_keys():
    """Check if all required API keys are present"""
    print_header("Checking API Keys")
    
    load_dotenv()
    
    keys_status = {
        "DEEPGRAM_API_KEY": os.getenv("DEEPGRAM_API_KEY"),
        "GEMINI_API_KEY": os.getenv("GEMINI_API_KEY"),
        "GROQ_API_KEY": os.getenv("GROQ_API_KEY"),
    }
    
    llm_provider = os.getenv("LLM_PROVIDER", "gemini")
    
    all_present = True
    
    # Check Deepgram (required)
    if keys_status["DEEPGRAM_API_KEY"]:
        print_success(f"Deepgram API Key: {keys_status['DEEPGRAM_API_KEY'][:8]}...")
    else:
        print_error("Deepgram API Key: MISSING (Required)")
        all_present = False
    
    # Check LLM keys based on provider
    if llm_provider == "gemini":
        if keys_status["GEMINI_API_KEY"]:
            print_success(f"Gemini API Key: {keys_status['GEMINI_API_KEY'][:8]}...")
        else:
            print_error("Gemini API Key: MISSING (Required for Gemini)")
            all_present = False
        
        if keys_status["GROQ_API_KEY"]:
            print_warning(f"Groq API Key: {keys_status['GROQ_API_KEY'][:8]}... (Not used, provider is Gemini)")
        else:
            print_warning("Groq API Key: Not set (Optional)")
    else:
        if keys_status["GROQ_API_KEY"]:
            print_success(f"Groq API Key: {keys_status['GROQ_API_KEY'][:8]}...")
        else:
            print_error("Groq API Key: MISSING (Required for Groq)")
            all_present = False
        
        if keys_status["GEMINI_API_KEY"]:
            print_warning(f"Gemini API Key: {keys_status['GEMINI_API_KEY'][:8]}... (Not used, provider is Groq)")
        else:
            print_warning("Gemini API Key: Not set (Optional)")
    
    print(f"\n{Fore.CYAN}Current LLM Provider: {Fore.WHITE}{llm_provider}")
    
    if not all_present:
        print(f"\n{Fore.YELLOW}Get API keys from:")
        print(f"{Fore.WHITE}Deepgram: https://deepgram.com")
        print(f"{Fore.WHITE}Gemini: https://aistudio.google.com/app/apikey")
        print(f"{Fore.WHITE}Groq: https://console.groq.com\n")
    
    return all_present

def check_audio_devices():
    """Check if audio devices are available"""
    print_header("Checking Audio Devices")
    
    try:
        import pyaudio
        p = pyaudio.PyAudio()
        
        # Check input devices
        input_devices = 0
        output_devices = 0
        
        for i in range(p.get_device_count()):
            info = p.get_device_info_by_index(i)
            if info['maxInputChannels'] > 0:
                input_devices += 1
            if info['maxOutputChannels'] > 0:
                output_devices += 1
        
        p.terminate()
        
        if input_devices > 0:
            print_success(f"Input devices (microphones): {input_devices}")
        else:
            print_error("No input devices found!")
            return False
        
        if output_devices > 0:
            print_success(f"Output devices (speakers): {output_devices}")
        else:
            print_error("No output devices found!")
            return False
        
        return True
        
    except Exception as e:
        print_error(f"Error checking audio devices: {e}")
        return False

def main():
    """Main verification function"""
    print_header("🎙️  VOICE ASSISTANT SETUP VERIFICATION")
    
    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Environment File", check_env_file),
        ("API Keys", check_api_keys),
        ("Audio Devices", check_audio_devices),
    ]
    
    results = {}
    
    for name, check_func in checks:
        try:
            results[name] = check_func()
        except Exception as e:
            print_error(f"Error during {name} check: {e}")
            results[name] = False
    
    # Summary
    print_header("VERIFICATION SUMMARY")
    
    all_passed = True
    for name, passed in results.items():
        if passed:
            print_success(f"{name}: PASSED")
        else:
            print_error(f"{name}: FAILED")
            all_passed = False
    
    print()
    
    if all_passed:
        print(f"{Fore.GREEN}{'='*60}")
        print(f"{Fore.GREEN}✅ ALL CHECKS PASSED!")
        print(f"{Fore.GREEN}{'='*60}")
        print(f"\n{Fore.CYAN}You can now run the voice assistant:")
        print(f"{Fore.WHITE}python src/main.py\n")
        return 0
    else:
        print(f"{Fore.RED}{'='*60}")
        print(f"{Fore.RED}❌ SOME CHECKS FAILED")
        print(f"{Fore.RED}{'='*60}")
        print(f"\n{Fore.YELLOW}Please fix the issues above before running the assistant.\n")
        return 1

if __name__ == "__main__":
    sys.exit(main())