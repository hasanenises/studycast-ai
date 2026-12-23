"""Opt-in Edge TTS synthesis without persistent files."""
import asyncio
import re

from app.rag import StudyCastError

DEFAULT_VOICE = "tr-TR-EmelNeural"
VOICES = (DEFAULT_VOICE, "tr-TR-AhmetNeural")


def _clean_for_speech(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"(?m)^[#*>\-]+\s*", "", text)).strip()


async def _synthesize_async(text: str, voice: str) -> bytes:
    import edge_tts
    audio = bytearray()
    async for chunk in edge_tts.Communicate(text=text, voice=voice).stream():
        if chunk["type"] == "audio":
            audio.extend(chunk["data"])
    if not audio:
        raise StudyCastError("Ses servisi boş yanıt verdi.")
    return bytes(audio)


def text_to_mp3(text: str, voice: str = DEFAULT_VOICE) -> bytes:
    cleaned = _clean_for_speech(text)
    if not cleaned:
        raise StudyCastError("Seslendirilecek metin boş.")
    if len(cleaned) > 20000:
        raise StudyCastError("Ses metni çok uzun (20.000 karakter sınırı).")
    if voice not in VOICES:
        raise StudyCastError("Desteklenmeyen ses.")
    return asyncio.run(_synthesize_async(cleaned, voice))
