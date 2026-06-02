"""
LISA Main Entry Point - Complete voice assistant with continuous listening.
"""
import os
import sys

# Ensure logs directory exists
os.makedirs(os.path.join(os.getcwd(), "logs"), exist_ok=True)

from LISA.lisa_brain import process
from LISA.speech_recognizer import ListeningLoop
from LISA.tts_engine import get_tts, speak_blocking


def main():
    """Run LISA main loop."""
    print("\n" + "="*60)
    print("  🎤 LISA VOICE ASSISTANT - STARTING UP")
    print("="*60 + "\n")
    
    try:
        # Initialize TTS (this will force female voice)
        print("[INIT] Initializing TTS engine with female voice...")
        tts = get_tts()
        speak_blocking("Hello! I'm Lisa. I'm ready to assist. Say Lisa to get my attention.")
        
        # Initialize listening loop
        print("[INIT] Initializing speech recognizer...")
        listener = ListeningLoop()
        
        # Start main loop
        print("[INIT] Starting main listening loop...\n")
        print("Say 'Lisa' to activate, then give me a command.")
        print("Try: 'Open calculator', 'What is the weather in London', 'Create a Word document'\n")
        
        # Run listener with command processor
        listener.run(command_callback=process)
    
    except KeyboardInterrupt:
        print("\n[EXIT] Shutting down gracefully...")
        speak_blocking("Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERROR] Fatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
