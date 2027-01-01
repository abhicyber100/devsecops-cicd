
import os
import secrets

import httpx
from dotenv import load_dotenv
from fastapi import (
    FastAPI,
    Request,
    HTTPException,
    Header,
    Depends,
)
from pydantic import BaseModel, Field, field_validator
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.ai_service import (
    ask_model,
    validate_prompt,
    PromptRejectedError,
    SensitiveOutputError,
)
from app.rag.service import ask_rag
from app.rag.security import DocumentInjectionError


load_dotenv()

app = FastAPI(title="DevSecOps Demo API")

limiter = Limiter(key_func=get_remote_address)

app.state.limiter = limiter
app.add_exception_handler(
    RateLimitExceeded,
    _rate_limit_exceeded_handler,
)


class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)

    @field_validator("prompt")
    @classmethod
    def validate_prompt_field(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("Prompt cannot be empty or whitespace")

        return value


async def verify_api_key(
    x_api_key: str | None = Header(default=None, alias="X-API-Key"),
):
    expected_api_key = os.getenv("AI_API_KEY")

    if not expected_api_key:
        raise HTTPException(
            status_code=503,
            detail="AI authentication is not configured",
        )

    if not x_api_key or not secrets.compare_digest(
        x_api_key,
        expected_api_key,
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing API key",
        )


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)

    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Cross-Origin-Resource-Policy"] = "same-origin"
    response.headers["Cache-Control"] = "no-store"

    return response


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/")
def home():
    return {"message": "Welcome to DevSecOps CI/CD"}


@app.post("/ai/chat")
@limiter.limit("10/minute")
async def ai_chat(
    request: Request,
    chat_request: ChatRequest,
    _: None = Depends(verify_api_key),
):
    try:
        validate_prompt(chat_request.prompt)

        answer = await ask_model(chat_request.prompt)

        return {"response": answer}

    except PromptRejectedError:
        raise HTTPException(
            status_code=400,
            detail="Prompt rejected by security validation",
        )

    except SensitiveOutputError:
        raise HTTPException(
            status_code=502,
            detail="Invalid response from AI service",
        )

    except ValueError:
        raise HTTPException(
            status_code=502,
            detail="Invalid response from AI service",
        )

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="AI service unavailable",
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="AI inference timed out",
        )

    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail="AI service returned an error",
        )


@app.post("/ai/rag")
@limiter.limit("10/minute")
async def ai_rag(
    request: Request,
    chat_request: ChatRequest,
    _: None = Depends(verify_api_key),
):
    try:
        validate_prompt(chat_request.prompt)

        result = await ask_rag(chat_request.prompt)

        return result

    except (PromptRejectedError, DocumentInjectionError):
        raise HTTPException(
            status_code=400,
            detail="RAG request rejected by security validation",
        )

    except SensitiveOutputError:
        raise HTTPException(
            status_code=502,
            detail="Invalid response from AI service",
        )

    except ValueError:
        raise HTTPException(
            status_code=502,
            detail="Invalid response from AI service",
        )

    except httpx.ConnectError:
        raise HTTPException(
            status_code=503,
            detail="AI service unavailable",
        )

    except httpx.TimeoutException:
        raise HTTPException(
            status_code=504,
            detail="AI inference timed out",
        )

    except httpx.HTTPStatusError:
        raise HTTPException(
            status_code=502,
            detail="AI service returned an error",
        )

