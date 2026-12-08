from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.schemas import PromptRequest, PromptResponse
from app.prompt_service import generate_structured_prompt

app = FastAPI(
    title="AI Prompt Generator API (Google Gemini)",
    description="Converts casual ideas into structured AI prompts in English or Hindi using Google Gemini.",
    version="2.1.0",
)

# Enable CORS so the React frontend (local or Vercel) can call this FastAPI server
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.FRONTEND_URL,
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    """Health check endpoint to verify that the backend server is live."""
    return {
        "status": "ok",
        "provider": "Google Gemini API",
        "model": settings.GEMINI_MODEL,
    }


@app.post("/api/generate-prompt", response_model=PromptResponse)
def create_prompt(payload: PromptRequest):
    """
    Receives user input and chosen language, calls Google Gemini with automatic
    error recovery, and returns a clean, structured prompt.
    """
    try:
        result = generate_structured_prompt(
            user_input=payload.user_input,
            language=payload.language,
            is_regenerate=payload.is_regenerate,
        )
        return PromptResponse(generated_prompt=result, language=payload.language)

    except ValueError as err:
        raise HTTPException(status_code=400, detail=str(err))
    except PermissionError as err:
        raise HTTPException(status_code=401, detail=str(err))
    except TimeoutError as err:
        raise HTTPException(status_code=504, detail=str(err))
    except RuntimeError as err:
        raise HTTPException(status_code=502, detail=str(err))
    except Exception:
        raise HTTPException(
            status_code=500,
            detail="An unexpected server error occurred. Please try again.",
        )
