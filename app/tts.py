import asyncio
import os
import re
import uuid

import edge_tts

DEFAULT_VOICE = "tr-TR-EmelNeural"
AUDIO_DIR = "data"


def _clean_for_speech(text: str) -> str:
    cleaned = re.sub(r"[#*_`>-]+", " ", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


async def _synthesize_async(text: str, output_path: str, voice: str) -> None:
    communicate = edge_tts.Communicate(text=text, voice=voice)
    await communicate.save(output_path)


def text_to_mp3(text: str, voice: str = DEFAULT_VOICE) -> str:
    cleaned = _clean_for_speech(text)
    if not cleaned:
        raise ValueError("Seslendirilecek metin boş.")

    os.makedirs(AUDIO_DIR, exist_ok=True)
    filename = f"studycast_{uuid.uuid4().hex[:8]}.mp3"
    output_path = os.path.join(AUDIO_DIR, filename)

    asyncio.run(_synthesize_async(cleaned, output_path, voice))
    return output_path