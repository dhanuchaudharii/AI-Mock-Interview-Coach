
import os
import tempfile
from pathlib import Path
from faster_whisper import WhisperModel


# Local model directory
BASE_DIR = Path(__file__).resolve().parents[3]

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "faster-whisper-base"
)

_model = None


def get_whisper_model():

    global _model

    if _model is None:

        if not (MODEL_PATH / "model.bin").exists():
            raise FileNotFoundError(
                f"Whisper model not found: {MODEL_PATH / 'model.bin'}"
            )

        _model = WhisperModel(
            str(MODEL_PATH),
            device="cpu",
            compute_type="int8",
            local_files_only=True
        )

    return _model


def transcribe_audio(audio_bytes: bytes) -> dict:

    if not audio_bytes:
        raise ValueError("Audio file is empty.")

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".wav"
        ) as temp_audio:

            temp_audio.write(audio_bytes)
            temp_path = temp_audio.name

        model = get_whisper_model()

        segments, info = model.transcribe(
            temp_path,
            beam_size=5,
            vad_filter=True
        )

        transcription = " ".join(
            segment.text.strip()
            for segment in segments
            if segment.text.strip()
        ).strip()

        if not transcription:
            raise ValueError("No speech detected.")

        return {
            "transcription": transcription,
            "language": info.language,
            "language_probability": round(
                info.language_probability,
                3
            )
        }

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
