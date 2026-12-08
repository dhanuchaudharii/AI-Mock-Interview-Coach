
from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.app.services.speech_to_text import (
    transcribe_audio,
    ENABLE_VOICE
)


router = APIRouter(
    prefix="/api/v1/voice",
    tags=["Voice Interview"]
)


@router.post("/transcribe")
def transcribe_voice(
    file: UploadFile = File(...)
):
    """
    Receive recorded audio and return its text transcription.
    """

    try:

        # Check whether voice transcription is enabled.
        if not ENABLE_VOICE:
            raise HTTPException(
                status_code=503,
                detail="Voice transcription is currently unavailable on this deployment. Please use Text-Based Interview."
            )

        audio_bytes = file.file.read()

        if not audio_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded audio is empty."
            )

        if len(audio_bytes) > 15 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="Audio file is too large. Maximum size is 15 MB."
            )

        result = transcribe_audio(audio_bytes)

        return {
            "status": "success",
            "message": "Audio transcribed successfully.",
            "transcription": result["transcription"],
            "language": result["language"],
            "language_probability": result["language_probability"]
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Speech transcription failed: {str(error)}"
        )

    finally:
        file.file.close()
