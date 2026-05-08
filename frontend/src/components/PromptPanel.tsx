type ThemeOption = {
  value: string
  label: string
  swatch: string  // preview dot color
  description: string
}

const THEMES: ThemeOption[] = [
  {
    value: 'default',
    label: 'Default',
    swatch: '#e2e8f0',
    description: 'Clean standard Form.io styling',
  },
  {
    value: 'modern-blue',
    label: 'Modern Blue',
    swatch: '#3B82F6',
    description: 'Blue gradients with card accents',
  },
  {
    value: 'modern-purple',
    label: 'Modern Purple',
    swatch: '#7C3AED',
    description: 'Purple gradients, elegant spacing',
  },
  {
    value: 'enterprise-dark',
    label: 'Enterprise Dark',
    swatch: '#0EA5E9',
    description: 'Dark navy with teal highlights',
  },
  {
    value: 'soft-green',
    label: 'Soft Green',
    swatch: '#16A34A',
    description: 'Friendly green, approachable feel',
  },
]

type PromptPanelProps = {
  prompt: string
  loading: boolean
  error: string | null
  theme: string
  onPromptChange: (value: string) => void
  onThemeChange: (value: string) => void
  onGenerate: () => void
}

export function PromptPanel({
  prompt,
  loading,
  error,
  theme,
  onPromptChange,
  onThemeChange,
  onGenerate,
}: PromptPanelProps) {
  const selectedTheme = THEMES.find((t) => t.value === theme) ?? THEMES[0]

  return (
    <div className="card shadow-sm w-100 h-100">
      <div className="card-body d-flex flex-column gap-3">

        {/* Header */}
        <div>
          <h2 className="h4 mb-1">Prompt Panel</h2>
          <p className="text-muted mb-0 small">
            Describe the form you want, then generate a live preview.
          </p>
        </div>

        {/* Prompt textarea */}
        <textarea
          className="form-control flex-grow-1"
          style={{ minHeight: '180px', resize: 'vertical' }}
          placeholder="Example: Build a customer feedback form with name, email, 1–5 rating, and comments."
          value={prompt}
          onChange={(e) => onPromptChange(e.target.value)}
        />

        {/* Theme selector */}
        <div>
          <label className="form-label small fw-semibold mb-1" htmlFor="theme-select">
            Theme
          </label>

          {/* Custom styled select with swatch preview */}
          <div className="dropdown w-100">
            <button
              id="theme-select"
              type="button"
              className="btn btn-outline-secondary w-100 d-flex align-items-center justify-content-between"
              data-bs-toggle="dropdown"
              aria-expanded="false"
              style={{ textAlign: 'left' }}
            >
              <span className="d-flex align-items-center gap-2">
                <Swatch color={selectedTheme.swatch} />
                <span>{selectedTheme.label}</span>
                <span className="text-muted small ms-1 d-none d-sm-inline">
                  — {selectedTheme.description}
                </span>
              </span>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="ms-2 flex-shrink-0" aria-hidden="true">
                <polyline points="6 9 12 15 18 9" />
              </svg>
            </button>

            <ul className="dropdown-menu w-100 shadow-sm">
              {THEMES.map((t) => (
                <li key={t.value}>
                  <button
                    type="button"
                    className={`dropdown-item d-flex align-items-center gap-2 py-2${t.value === theme ? ' active' : ''}`}
                    onClick={() => onThemeChange(t.value)}
                  >
                    <Swatch color={t.swatch} />
                    <span className="fw-medium">{t.label}</span>
                    <span className="text-muted small ms-auto">{t.description}</span>
                  </button>
                </li>
              ))}
            </ul>
          </div>

          {/* Inline colour strip preview */}
          <div className="d-flex gap-1 mt-2" role="group" aria-label="Quick theme select">
            {THEMES.map((t) => (
              <button
                key={t.value}
                type="button"
                title={t.label}
                aria-label={`Select ${t.label} theme`}
                onClick={() => onThemeChange(t.value)}
                style={{
                  width: 28,
                  height: 28,
                  borderRadius: '50%',
                  background: t.swatch,
                  border: t.value === theme ? '3px solid #0d6efd' : '2px solid transparent',
                  outline: t.value === theme ? '2px solid #fff' : 'none',
                  outlineOffset: '-4px',
                  cursor: 'pointer',
                  boxShadow: t.value === theme ? '0 0 0 2px #0d6efd' : '0 1px 3px rgba(0,0,0,.15)',
                  transition: 'box-shadow .15s, border .15s',
                  padding: 0,
                }}
              />
            ))}
          </div>
        </div>

        {/* Error banner */}
        {error ? (
          <div className="alert alert-danger py-2 mb-0 d-flex align-items-center gap-2">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" className="flex-shrink-0" aria-hidden="true">
              <circle cx="12" cy="12" r="10" />
              <line x1="12" y1="8" x2="12" y2="12" />
              <line x1="12" y1="16" x2="12.01" y2="16" />
            </svg>
            <span>{error}</span>
          </div>
        ) : null}

        {/* Generate button */}
        <button
          type="button"
          className="btn btn-primary w-100 d-flex align-items-center justify-content-center gap-2"
          onClick={onGenerate}
          disabled={loading}
        >
          {loading ? (
            <>
              <span className="spinner-border spinner-border-sm" role="status" aria-hidden="true" />
              Generating…
            </>
          ) : (
            <>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <path d="M12 2L2 7l10 5 10-5-10-5z" />
                <path d="M2 17l10 5 10-5" />
                <path d="M2 12l10 5 10-5" />
              </svg>
              Generate Form
            </>
          )}
        </button>
      </div>
    </div>
  )
}

// ── Small helper ────────────────────────────────────────────────────────────

function Swatch({ color }: { color: string }) {
  return (
    <span
      style={{
        display: 'inline-block',
        width: 14,
        height: 14,
        borderRadius: '50%',
        background: color,
        border: '1px solid rgba(0,0,0,.12)',
        flexShrink: 0,
      }}
      aria-hidden="true"
    />
  )
}