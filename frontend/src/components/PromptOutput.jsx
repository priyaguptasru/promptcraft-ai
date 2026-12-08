import { useState } from "react";
import {
  AlertCircle,
  Check,
  Copy,
  Edit3,
  RefreshCw,
  Sparkles,
  Trash2,
} from "lucide-react";

export default function PromptOutput({
  generatedPrompt,
  setGeneratedPrompt,
  isLoading,
  error,
  canRegenerate,
  onRegenerate,
  onClear,
}) {
  const [copied, setCopied] = useState(false);
  const [isEditing, setIsEditing] = useState(false);

  // Copies the generated (or edited) prompt to the user's clipboard
  const handleCopy = async () => {
    if (!generatedPrompt) return;
    try {
      await navigator.clipboard.writeText(generatedPrompt);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      alert("Could not copy automatically. Please select the text and copy manually.");
    }
  };

  const handleClearAll = () => {
    setIsEditing(false);
    setCopied(false);
    onClear();
  };

  return (
    <section className="flex flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-6">
      {/* Header & Action Toolbar */}
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
        <div>
          <h2 className="text-base font-semibold text-slate-900">
            2. Generated Professional Prompt
          </h2>
          <p className="text-sm text-slate-500">
            Ready to paste into ChatGPT, Claude, or Gemini.
          </p>
        </div>

        {/* Action Buttons */}
        {generatedPrompt && !isLoading && (
          <div className="flex flex-wrap items-center gap-1.5">
            <button
              type="button"
              onClick={handleCopy}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50"
            >
              {copied ? (
                <>
                  <Check className="h-3.5 w-3.5 text-emerald-600" />
                  <span className="text-emerald-700">Copied!</span>
                </>
              ) : (
                <>
                  <Copy className="h-3.5 w-3.5" />
                  Copy
                </>
              )}
            </button>

            <button
              type="button"
              onClick={() => setIsEditing((prev) => !prev)}
              className={`inline-flex items-center gap-1.5 rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
                isEditing
                  ? "border-indigo-600 bg-indigo-50 text-indigo-700"
                  : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
              }`}
            >
              <Edit3 className="h-3.5 w-3.5" />
              {isEditing ? "Done Editing" : "Edit"}
            </button>

            <button
              type="button"
              onClick={() => {
                setIsEditing(false);
                onRegenerate();
              }}
              disabled={!canRegenerate}
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-medium text-slate-700 transition hover:bg-slate-50 disabled:opacity-50"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              Regenerate
            </button>

            <button
              type="button"
              onClick={handleClearAll}
              className="inline-flex items-center gap-1.5 rounded-lg border border-rose-200 bg-white px-3 py-1.5 text-xs font-medium text-rose-600 transition hover:bg-rose-50"
            >
              <Trash2 className="h-3.5 w-3.5" />
              Clear
            </button>
          </div>
        )}
      </div>

      {/* Error Message Banner */}
      {error && (
        <div className="mb-4 flex items-start gap-2.5 rounded-xl border border-rose-200 bg-rose-50 p-3.5 text-sm text-rose-700">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <p>{error}</p>
        </div>
      )}

      {/* Content Area: Loading / Output / Empty State */}
      <div className="flex flex-1 flex-col">
        {isLoading ? (
          <div className="flex min-h-[260px] flex-1 flex-col justify-center gap-3 rounded-xl border border-slate-200 bg-slate-50 p-6">
            <div className="h-4 w-1/3 animate-pulse rounded bg-slate-200" />
            <div className="h-3.5 w-full animate-pulse rounded bg-slate-200" />
            <div className="h-3.5 w-11/12 animate-pulse rounded bg-slate-200" />
            <div className="h-3.5 w-4/5 animate-pulse rounded bg-slate-200" />
            <div className="mt-2 h-4 w-1/4 animate-pulse rounded bg-slate-200" />
            <div className="h-3.5 w-5/6 animate-pulse rounded bg-slate-200" />
            <p className="mt-3 text-center text-xs font-medium text-indigo-600">
              Analyzing intent and structuring your prompt...
            </p>
          </div>
        ) : generatedPrompt ? (
          isEditing ? (
            <textarea
              value={generatedPrompt}
              onChange={(e) => setGeneratedPrompt(e.target.value)}
              rows={12}
              className="min-h-[260px] w-full flex-1 resize-y rounded-xl border-2 border-indigo-400 bg-white p-4 font-mono text-sm leading-relaxed text-slate-800 focus:outline-none"
            />
          ) : (
            <div className="min-h-[260px] flex-1 overflow-y-auto whitespace-pre-wrap rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm leading-relaxed text-slate-800">
              {generatedPrompt}
            </div>
          )
        ) : (
          <div className="flex min-h-[260px] flex-1 flex-col items-center justify-center rounded-xl border border-dashed border-slate-300 bg-slate-50/70 p-8 text-center">
            <div className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl bg-indigo-50 text-indigo-600">
              <Sparkles className="h-6 w-6" />
            </div>
            <h3 className="text-sm font-semibold text-slate-800">
              Your engineered prompt will appear here
            </h3>
            <p className="mt-1 max-w-xs text-xs text-slate-500">
              Enter your idea on the left, choose English or Hindi, and click{" "}
              <span className="font-semibold text-slate-700">Generate Prompt</span>.
            </p>
          </div>
        )}
      </div>
    </section>
  );
}
