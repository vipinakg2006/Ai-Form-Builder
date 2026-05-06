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
    <div className="card shadow-sm w-100 h-100">
      <div className="card-body d-flex flex-column">
        <div className="mb-3">
          <h2 className="h4 mb-1">Prompt Panel</h2>
          <p className="text-muted mb-0">
          Describe the form you want, then generate a live preview.
          </p>
        </div>

        <textarea
          className="form-control flex-grow-1"
          style={{ minHeight: '220px' }}
          placeholder="Example: Build a customer feedback form with name, email, 1-5 rating, and comments."
          value={prompt}
          onChange={(event) => onPromptChange(event.target.value)}
        />

        {error ? <div className="alert alert-danger py-2 mt-3 mb-0">{error}</div> : null}

        <button type="button" className="btn btn-primary w-100 mt-3" onClick={onGenerate} disabled={loading}>
          {loading ? 'Generating...' : 'Generate Form'}
        </button>
      </div>
    </div>
  )
}
