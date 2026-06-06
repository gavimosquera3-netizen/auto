import subprocess
import platform
import os


def tts(text: str, voice: str = "") -> dict:
    """Text-to-speech: speak text aloud."""
    system = platform.system()
    try:
        if system == "Linux":
            # Try espeak, then festival, then spd-say
            for cmd, args in [
                (["spd-say", text], "speech-dispatcher"),
                (["espeak", text], "espeak"),
                (["festival", "--tts"], "festival (pipe)")
            ]:
                try:
                    if cmd[0] == "festival":
                        p = subprocess.run(cmd, input=text, text=True, timeout=10)
                    else:
                        p = subprocess.run(cmd, capture_output=True, timeout=10)
                    if p.returncode == 0:
                        return {"success": True, "engine": cmd[0]}
                except FileNotFoundError:
                    continue
            return {"success": False, "error": "No TTS engine found (install espeak, speech-dispatcher, or festival)"}

        elif system == "Windows":
            ps_script = f"""
            Add-Type -AssemblyName System.Speech
            $synth = New-Object System.Speech.Synthesis.SpeechSynthesizer
            $synth.Speak('{text.replace("'", "''")}')
            """
            subprocess.run(["powershell", "-Command", ps_script], timeout=30)
            return {"success": True, "engine": "windows-tts"}

        elif system == "Darwin":
            subprocess.run(["say", text], timeout=30)
            return {"success": True, "engine": "say"}

        return {"success": False, "error": f"Unsupported OS: {system}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def stt(audio_file: str) -> dict:
    """Speech-to-text: transcribe audio file to text."""
    try:
        import whisper
        model = whisper.load_model("tiny")
        result = model.transcribe(audio_file)
        return {"success": True, "text": result["text"].strip(), "language": result.get("language", "")}
    except ImportError:
        return {"success": False, "error": "whisper no instalado. pip install openai-whisper"}
    except Exception as e:
        return {"success": False, "error": str(e)}


TOOLS = [
    {
        "name": "tts",
        "description": "Convierte texto a voz y lo reproduce. Linux: espeak/spd-say, Windows: SAPI, Mac: say.",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Texto a hablar"},
                "voice": {"type": "string", "description": "Voz (opcional)", "default": ""}
            },
            "required": ["text"]
        },
        "handler": tts
    },
    {
        "name": "stt",
        "description": "Transcribe un archivo de audio a texto usando Whisper. Requiere: pip install openai-whisper",
        "parameters": {
            "type": "object",
            "properties": {
                "audio_file": {"type": "string", "description": "Ruta del archivo de audio (.wav, .mp3, etc)"}
            },
            "required": ["audio_file"]
        },
        "handler": stt
    }
]
