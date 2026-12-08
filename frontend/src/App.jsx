import { useState } from "react";
import Navbar from "./components/Navbar";
import PromptInput from "./components/PromptInput";
import PromptOutput from "./components/PromptOutput";
import { generatePrompt } from "./api/promptApi";

export default function App() {
  const [userInput, setUserInput] = useState("");
  const [language, setLanguage] = useState("English");
  const [generatedPrompt, setGeneratedPrompt] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

  // Handles both initial generation and regeneration requests
  const handleGenerate = async (isRegenerate = false) => {
    if (userInput.trim().length < 5) {
      setError("Please write at least 5 characters describing what you need.");
      return;
    }

    setIsLoading(true);
    setError("");

    try {
      const data = await generatePrompt({
        userInput,
        language,
        isRegenerate,
      });
      setGeneratedPrompt(data.generated_prompt);
    } catch (err) {
      setError(err.message || "Something went wrong while generating the prompt.");
    } finally {
      setIsLoading(false);
    }
  };

  // Clears the output panel and any active error banner
  const handleClearOutput = () => {
    setGeneratedPrompt("");
    setError("");
  };

  return (
    <div className="flex min-h-screen flex-col bg-slate-50">
      <Navbar />

      <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-8 sm:px-6">
        {/* Hero Intro */}
        <div className="mb-8 text-center">
          <h2 className="text-2xl font-bold tracking-tight text-slate-900 sm:text-3xl">
            Transform Rough Ideas into{" "}
            <span className="text-indigo-600">High-Impact AI Prompts</span>
          </h2>
          <p className="mx-auto mt-2 max-w-2xl text-sm text-slate-600 sm:text-base">
            Describe your goal in plain language or story format. Our AI structures
            your intent with clear roles, steps, and constraints—in English or Hindi.
          </p>
        </div>

        {/* Responsive 2-Column Workspace */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <PromptInput
            userInput={userInput}
            setUserInput={setUserInput}
            language={language}
            setLanguage={setLanguage}
            isLoading={isLoading}
            onGenerate={handleGenerate}
          />

          <PromptOutput
            generatedPrompt={generatedPrompt}
            setGeneratedPrompt={setGeneratedPrompt}
            isLoading={isLoading}
            error={error}
            canRegenerate={userInput.trim().length >= 5}
            onRegenerate={() => handleGenerate(true)}
            onClear={handleClearOutput}
          />
        </div>
      </main>

      <footer className="border-t border-slate-200 bg-white py-4 text-center text-xs text-slate-500">
        Built with React, Tailwind CSS, FastAPI &amp; Google Gemini
      </footer>
    </div>
  );
}
