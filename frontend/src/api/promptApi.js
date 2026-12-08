const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000"
).replace(/\/+$/, "");

// 75 seconds allows Render's free tier to wake up after 15 minutes of inactivity
const REQUEST_TIMEOUT_MS = 75000;

/**
 * Sends the user's raw idea to the FastAPI backend and returns the generated prompt.
 */
export async function generatePrompt({
  userInput,
  language,
  isRegenerate = false,
}) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  let response;

  try {
    response = await fetch(`${API_BASE_URL}/api/generate-prompt`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      signal: controller.signal,
      body: JSON.stringify({
        user_input: userInput,
        language,
        is_regenerate: isRegenerate,
      }),
    });
  } catch (err) {
    if (err.name === "AbortError") {
      throw new Error(
        "The server took too long to wake up or respond. Please click Generate Prompt again.",
      );
    }
    throw new Error(
      "Cannot reach the server. Check your internet connection or verify that the backend is online.",
    );
  } finally {
    clearTimeout(timeoutId);
  }

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    // Handle FastAPI Pydantic validation errors (422)
    if (Array.isArray(data.detail)) {
      const firstMessage = data.detail[0]?.msg || "Invalid input provided.";
      throw new Error(firstMessage.replace(/^Value error,\s*/i, ""));
    }

    if (typeof data.detail === "string" && data.detail.trim()) {
      throw new Error(data.detail);
    }

    if (response.status === 429) {
      throw new Error(
        "Too many requests right now. Please wait 15 seconds and try again.",
      );
    }
    if (response.status === 503 || response.status === 504) {
      throw new Error(
        "The server is temporarily busy or waking up. Please try again in a few seconds.",
      );
    }

    throw new Error("Failed to generate prompt. Please try again.");
  }

  if (!data.generated_prompt || !data.generated_prompt.trim()) {
    throw new Error(
      "Received an empty prompt from the server. Please try again.",
    );
  }

  return data;
}
