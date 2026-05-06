type PromptPanelProps = {
  prompt: string
  loading: boolean
  error: string | null
  onPromptChange: (value: string) => void
  onGenerate: () => void
}

export function PromptPanel({
  prompt,
  loading,
  error,
  onPromptChange,
  onGenerate,
}: PromptPanelProps) {
  return (
    <div className="flex h-full flex-col gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div>
        <h2 className="text-xl font-semibold text-slate-900">Prompt Panel</h2>
        <p className="mt-1 text-sm text-slate-500">
          Describe the form you want, then generate a live preview.
        </p>
      </div>

      <textarea
        className="min-h-[220px] w-full resize-y rounded-xl border border-slate-300 bg-slate-50 p-3 text-sm text-slate-900 outline-none transition focus:border-sky-500 focus:ring-2 focus:ring-sky-200"
        placeholder="Example: Build a customer feedback form with name, email, 1-5 rating, and comments."
        value={prompt}
        onChange={(event) => onPromptChange(event.target.value)}
      />

      {error ? (
        <div className="rounded-lg border border-rose-200 bg-rose-50 px-3 py-2 text-sm text-rose-700">
          {error}
        </div>
      ) : null}

      <button
        type="button"
        className="inline-flex items-center justify-center rounded-xl bg-sky-600 px-4 py-2 text-sm font-semibold text-white transition hover:bg-sky-700 disabled:cursor-not-allowed disabled:bg-slate-300"
        onClick={onGenerate}
        disabled={loading}
      >
        {loading ? 'Generating...' : 'Generate Form'}
      </button>
    </div>
  )
}
