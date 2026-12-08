from openai import (
    OpenAI,
    AuthenticationError,
    RateLimitError,
    NotFoundError,
    APIError,
)
from app.config import settings

# Free-tier Gemini models tried in order if the primary model hits a rate limit
FALLBACK_MODELS = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
]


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


def generate_structured_prompt(
    user_input: str, language: str, is_regenerate: bool = False
) -> str:
    """
    Calls Google Gemini's OpenAI-compatible API and returns an engineer-grade prompt.
    Automatically falls back across free-tier models if one hits a rate limit.
    """

    if (
        not settings.GEMINI_API_KEY
        or settings.GEMINI_API_KEY == "your_gemini_api_key_here"
    ):
        raise ValueError(
            "Gemini API key is not configured. Open backend/.env and paste your free AIza... key from Google AI Studio."
        )

    client = OpenAI(
        api_key=settings.GEMINI_API_KEY,
        base_url=settings.GEMINI_BASE_URL,
    )
    system_instruction = build_system_instruction(language, is_regenerate)

    # Build a deduplicated list starting with the configured model, followed by fallbacks
    models_to_try = list(dict.fromkeys([settings.GEMINI_MODEL, *FALLBACK_MODELS]))
    last_rate_limit_error = None

    for model_name in models_to_try:
        try:
            response = client.chat.completions.create(
                model=model_name,
                # Keeps responses fast and avoids excessive thinking tokens
                reasoning_effort="low",
                # Balanced creativity for sharp, structured engineering
                temperature=0.75 if is_regenerate else 0.55,
                messages=[
                    {"role": "system", "content": system_instruction},
                    {
                        "role": "user",
                        "content": f"Engineer a compact, high-impact AI prompt for this input:\n\n{user_input}",
                    },
                ],
            )

            content = response.choices[0].message.content
            if content and content.strip():
                return content.strip()

        except AuthenticationError:
            raise PermissionError(
                "Invalid Gemini API key. Please check GEMINI_API_KEY in your environment settings."
            )
        except (RateLimitError, NotFoundError) as exc:
            # Automatically try the next free-tier Gemini model in the list
            last_rate_limit_error = exc
            continue
        except APIError as exc:
            raise RuntimeError(f"Gemini API error: {exc}")

    if last_rate_limit_error:
        raise RuntimeError(
            "All free-tier Gemini models are temporarily busy. Please wait 15 seconds and click Generate again."
        )

    raise RuntimeError("Gemini returned an empty response. Please try again.")
