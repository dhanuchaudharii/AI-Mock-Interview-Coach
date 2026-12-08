
from fastapi import APIRouter, UploadFile, File, Form, HTTPException

from backend.app.services.resume_parser import extract_text_from_pdf
from backend.app.services.resume_analyzer import analyze_resume_text


router = APIRouter()


# ==================================================
# RESUME PDF UPLOAD AND ANALYSIS
# ==================================================

@router.post("/upload")
async def upload_resume(
    file: UploadFile = File(...),
    target_role: str = Form("AI/ML Engineer")
):

    # Validate filename
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="Please upload a resume PDF."
        )

    # Validate PDF format
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported."
        )

    # Validate target role
    if not target_role.strip():
        raise HTTPException(
            status_code=400,
            detail="Target role cannot be empty."
        )

    try:
        # Read uploaded PDF
        file_bytes = await file.read()

        if not file_bytes:
            raise HTTPException(
                status_code=400,
                detail="Uploaded PDF is empty."
            )

        # Maximum file size: 10 MB
        if len(file_bytes) > 10 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="PDF size must not exceed 10 MB."
            )

        # Extract text from PDF
        resume_text = extract_text_from_pdf(file_bytes)

        # Analyze extracted resume text
        analysis = analyze_resume_text(
            resume_text=resume_text,
            target_role=target_role.strip()
        )

        # Return analysis result
        return {
            "status": "success",
            "message": "Resume analyzed successfully.",
            "filename": file.filename,
            "target_role": target_role.strip(),
            "analysis": analysis
        }

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        print("Resume analysis error:", str(error))
        raise HTTPException(
            status_code=500,
            detail="Resume analysis failed due to an internal server error."
        )

    finally:
        await file.close()
