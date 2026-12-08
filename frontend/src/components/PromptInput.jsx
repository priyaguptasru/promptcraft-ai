import { Globe, Loader2, Sparkles, X } from "lucide-react";

const SAMPLE_IDEAS = [
  "Write a friendly cold email to a startup founder asking for a Python internship.",
  "Create a 7-day beginner study plan for learning React and FastAPI together.",
  "मुझे अपने छोटे बेकरी बिज़नेस के लिए इंस्टाग्राम पोस्ट का आइडिया और कैप्शन चाहिए।",
];

export default function PromptInput({
  userInput,
  setUserInput,
  language,
  setLanguage,
  isLoading,
  onGenerate,
}) {
  const handleSubmit = (e) => {
    e.preventDefault();
    onGenerate(false);
  };

  return (
    <section className="flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            1. Describe Your Idea
          </h2>
          <p className="text-sm text-slate-500">
            Write casually, like a story or a rough note—we will structure it for you.
          </p>
        </div>

        {userInput && (
          <button
            type="button"
            onClick={() => setUserInput("")}
            className="inline-flex items-center gap-1 rounded-lg px-2 py-1 text-xs font-medium text-slate-500 transition hover:bg-slate-100 hover:text-slate-700"
            title="Clear input text"
          >
            <X className="h-3.5 w-3.5" />
            Clear input
          </button>
        )}
      </div>

      <form onSubmit={handleSubmit} className="flex flex-1 flex-col gap-4">
        {/* Large Idea Textarea */}
        <div className="relative flex-1">
          <textarea
            id="idea-input"
            rows={8}
            value={userInput}
            onChange={(e) => setUserInput(e.target.value)}
            placeholder="Example: I want to launch a fitness YouTube channel for busy office workers. Help me brainstorm a content strategy, video tone, and 5 starter video ideas..."
            maxLength={4000}
            className="h-full min-h-[200px] w-full resize-y rounded-xl border border-slate-300 bg-slate-50/50 p-4 text-sm leading-relaxed text-slate-800 placeholder-slate-400 transition focus:border-indigo-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-indigo-500/20"
          />
          <span className="mt-1 block text-right text-xs text-slate-400">
            {userInput.length} / 4000 characters
          </span>
        </div>

        {/* Quick Example Chips */}
        <div>
          <p className="mb-2 text-xs font-medium text-slate-500">
            Try a quick example:
          </p>
          <div className="flex flex-wrap gap-2">
            {SAMPLE_IDEAS.map((sample, index) => (
              <button
                key={index}
                type="button"
                onClick={() => setUserInput(sample)}
                className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-left text-xs text-slate-600 transition hover:border-indigo-300 hover:bg-indigo-50 hover:text-indigo-700"
              >
                {sample.length > 52 ? `${sample.slice(0, 52)}...` : sample}
              </button>
            ))}
          </div>
        </div>

        {/* Language Selector & Submit Button */}
        <div className="mt-2 flex flex-col gap-3 border-t border-slate-100 pt-4 sm:flex-row sm:items-center sm:justify-between">
          <div className="flex items-center gap-2">
            <Globe className="h-4 w-4 text-slate-500" />
            <span className="text-sm font-medium text-slate-700">Output:</span>
            <div className="inline-flex rounded-lg border border-slate-200 bg-slate-100 p-0.5">
              {["English", "Hindi"].map((lang) => (
                <button
                  key={lang}
                  type="button"
                  onClick={() => setLanguage(lang)}
                  className={`rounded-md px-3 py-1.5 text-xs font-semibold transition ${
                    language === lang
                      ? "bg-white text-indigo-700 shadow-sm"
                      : "text-slate-600 hover:text-slate-900"
                  }`}
                >
                  {lang === "Hindi" ? "Hindi (हिंदी)" : "English"}
                </button>
              ))}
            </div>
          </div>

          <button
            type="submit"
            disabled={isLoading || userInput.trim().length < 5}
            className="inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-indigo-300"
          >
            {isLoading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Generating...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                Generate Prompt
              </>
            )}
          </button>
        </div>
      </form>
    </section>
  );
}
