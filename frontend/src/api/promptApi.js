const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

/**
 * Sends the user's raw idea to the FastAPI backend and returns the generated prompt.
 */
export async function generatePrompt({
  userInput,
  language,
  isRegenerate = false,
}) {
  let response;

  try {
    response = await fetch(`${API_BASE_URL}/api/generate-prompt`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        user_input: userInput,
        language,
        is_regenerate: isRegenerate,
      }),
    });
  } catch {
    // Triggered when the FastAPI backend is offline or unreachable
    throw new Error(
      "Cannot reach the server. Make sure the FastAPI backend is running on port 8000."
    );
  }

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    // FastAPI Pydantic validation errors return an array under 'detail'
    if (Array.isArray(data.detail)) {
      const firstMessage = data.detail[0]?.msg || "Invalid input provided.";
      throw new Error(firstMessage);
    }
    throw new Error(data.detail || "Failed to generate prompt. Please try again.");
  }

  return data;
}
