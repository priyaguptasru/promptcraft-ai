import time
from openai import (
    OpenAI,
    AuthenticationError,
    PermissionDeniedError,
    BadRequestError,
    RateLimitError,
    NotFoundError,
    APIConnectionError,
    APITimeoutError,
    APIStatusError,
    APIError,
)
from app.config import settings

# Free-tier Gemini models ordered by reliability and speed
FALLBACK_MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.8-flash",
    "gemini-3.1-flash-lite",
]

# HTTP status codes that represent temporary model/server issues worth retrying
RETRYABLE_STATUS_CODES = {404, 429, 500, 502, 503, 504}


def build_system_instruction(language: str, is_regenerate: bool) -> str:
    """
    Teaches Gemini to write compact, high-precision prompts using real
    prompt-engineering techniques (role framing, concrete scope, negative
    constraints, and exact output format) without essay-length fluff.
    """
    language_rule = (
        "Write the ENTIRE prompt—including section labels like भूमिका (Role), कार्य (Task), "
        "नियम (Constraints), and आउटपुट प्रारूप (Output Format)—in clear, natural, professional "
        "Hindi (Devanagari script). Keep standard technical terms easy to understand."
        if language == "Hindi"
        else "Write the ENTIRE prompt in sharp, natural, professional English."
    )

    variation_note = (
        "The user clicked Regenerate: preserve the exact goal and compact length, "
        "but use a noticeably different framing, angle, or output structure."
        if is_regenerate
        else ""
    )

    return f"""
You are a Senior Prompt Engineer. Transform the user's raw idea, question, or story into a
compact, high-impact, ready-to-use prompt that works across ALL AI models (ChatGPT, Claude, Gemini, etc.).

Core Prompt-Engineering Principles:
1. High Signal, No Essay Fluff: Keep total length tight (around 90 to 160 words). Every line must add clarity, precision, or control—never write filler paragraphs.
2. Upgrade Vague Input into Concrete Scope: Infer smart, domain-relevant specifics that match the user's intent (e.g., experience level, audience, concrete subtopics, realistic quantities) without inventing unrelated goals.
3. Add Guardrails (Negative Constraints): Include 1–2 sharp rules telling the AI what to avoid (e.g., generic clichés, surface-level basics, fluff).
4. Define the Exact Output Format: Specify how the AI should structure its final answer (e.g., grouped sections, numbered steps, table, key takeaways, follow-ups).
5. Use Reusable Placeholders Only When Needed: If a specific personal detail is missing (like [Company Name] or [Target Audience]), insert a clean bracketed placeholder instead of guessing.
6. Match the Prompt Format to the Task:
   - For text, coding, business, learning, or strategy tasks, use this compact, scannable layout:
     Role: <1 crisp line>
     Task: <1 crisp line stating the exact goal>
     Scope / Key Details:
     - <3 to 4 concrete, specific bullets>
     Constraints:
     - <1 to 2 sharp quality rules / what to avoid>
     Output Format: <1–2 concise lines defining exact structure>
   - For image/video generation requests, skip the labels above and write one dense, vivid visual prompt covering subject, action, setting, lighting, composition, style, and mood.
7. Direct Output Only: Return ONLY the final copy-ready prompt. Never add commentary before or after it.
8. Language: {language_rule}
{variation_note}

Example of the exact quality and compactness expected:
User Input: "Give me interview questions for python full stack 5 yrs exp"
Output:
Role: Act as a Principal Software Engineer and technical hiring manager.

Task: Create 12 senior-level interview questions for a Python Full Stack Developer with 5 years of experience.

Scope:
- Backend: Python internals, Django/FastAPI, async processing, REST/GraphQL API design & security
- Frontend: Modern JS/React, state management, rendering performance
- Data & System Design: SQL/NoSQL indexing, query optimization, caching, scaling trade-offs
- Production Scenarios: Debugging real-world failures and architectural decisions

Constraints:
- Skip basic syntax and textbook definition questions.
- Focus on practical trade-offs, edge cases, and hands-on depth.

Output Format: Group by category. For each question, list (1) the question, (2) 2–3 key points a strong candidate should cover, and (3) one probing follow-up question.
""".strip()


def _call_model(
    client: OpenAI, model_name: str, messages: list[dict], temperature: float
):
    """
    Calls a single Gemini model. If a specific model rejects `reasoning_effort`,
    automatically retries that same model without the parameter.
    """
    try:
        return client.chat.completions.create(
            model=model_name,
            reasoning_effort="low",
            temperature=temperature,
            messages=messages,
        )
    except BadRequestError as exc:
        if "reasoning_effort" in str(exc).lower():
            return client.chat.completions.create(
                model=model_name,
                temperature=temperature,
                messages=messages,
            )
        raise


def generate_structured_prompt(
    user_input: str, language: str, is_regenerate: bool = False
) -> str:
    """
    Calls Google Gemini's OpenAI-compatible API and returns an engineer-grade prompt.
    Handles missing/invalid API keys, safety blocks, timeouts, network drops,
    rate limits (429), missing models (404), and server overloads (500/502/503/504).
    """
    if (
        not settings.GEMINI_API_KEY
        or settings.GEMINI_API_KEY == "your_gemini_api_key_here"
    ):
        raise ValueError(
            "Gemini API key is not configured. Add GEMINI_API_KEY to your environment settings."
        )

    client = OpenAI(
        api_key=settings.GEMINI_API_KEY,
        base_url=settings.GEMINI_BASE_URL,
        timeout=30.0,
        max_retries=0,  # Managed explicitly below across fallback models
    )

    system_instruction = build_system_instruction(language, is_regenerate)
    temperature = 0.75 if is_regenerate else 0.55
    messages = [
        {"role": "system", "content": system_instruction},
        {
            "role": "user",
            "content": f"Engineer a compact, high-impact AI prompt for this input:\n\n{user_input}",
        },
    ]

    # Deduplicate while preserving priority: configured model first, then fallbacks
    models_to_try = list(
        dict.fromkeys(m for m in [settings.GEMINI_MODEL, *FALLBACK_MODELS] if m)
    )

    last_error_type = None

    for model_name in models_to_try:
        try:
            response = _call_model(client, model_name, messages, temperature)

            if not response.choices:
                last_error_type = "empty"
                continue

            choice = response.choices[0]
            finish_reason = getattr(choice, "finish_reason", None)
            content = choice.message.content if choice.message else None

            if finish_reason == "content_filter":
                raise ValueError(
                    "Your input triggered AI safety filters. Please rephrase your idea and try again."
                )

            if content and content.strip():
                return content.strip()

            # Empty text response -> try next fallback model
            last_error_type = "empty"
            time.sleep(0.4)
            continue

        except (AuthenticationError, PermissionDeniedError):
            raise PermissionError(
                "Invalid or unauthorized Gemini API key. Please verify GEMINI_API_KEY in Render/backend settings."
            )
        except BadRequestError as exc:
            raise ValueError(f"Invalid request sent to AI service: {exc.message}")
        except APITimeoutError:
            last_error_type = "timeout"
            continue
        except APIConnectionError:
            last_error_type = "connection"
            time.sleep(0.5)
            continue
        except APIStatusError as exc:
            if exc.status_code in RETRYABLE_STATUS_CODES:
                last_error_type = f"http_{exc.status_code}"
                time.sleep(0.5)
                continue
            raise RuntimeError(f"Gemini API error ({exc.status_code}): {exc.message}")
        except APIError:
            last_error_type = "api_error"
            time.sleep(0.5)
            continue

    if last_error_type == "timeout":
        raise TimeoutError(
            "The AI service took too long to respond. Please try again in a moment."
        )
    if last_error_type == "connection":
        raise RuntimeError(
            "Unable to connect to Google Gemini servers. Please check network connectivity and try again."
        )
    if last_error_type == "http_429":
        raise RuntimeError(
            "Free-tier rate limit reached across all available models. Please wait 15 seconds and try again."
        )
    if last_error_type in {"http_500", "http_502", "http_503", "http_504"}:
        raise RuntimeError(
            "Google Gemini's free servers are temporarily overloaded. Please wait 10 seconds and click Generate again."
        )

    raise RuntimeError(
        "The AI model returned an empty response. Please rephrase your idea or try again."
    )
