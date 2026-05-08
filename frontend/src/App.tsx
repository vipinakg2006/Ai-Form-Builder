import { useState } from 'react'
import { FormPreview } from './components/FormPreview'
import { PromptPanel } from './components/PromptPanel'
import type { FormioSchema } from './types/form'

type ThemeOption =
  | 'default'
  | 'modern-blue'
  | 'modern-purple'
  | 'enterprise-dark'
  | 'soft-green'

type GenerateMode =
  | 'form'
  | 'page'

type GenerateFormRequest = {
  prompt: string
  theme: ThemeOption
}

function App() {
  const [prompt, setPrompt] = useState('')

  const [theme, setTheme] =
    useState<ThemeOption>('default')

  const [mode, setMode] =
    useState<GenerateMode>('form')

  const [loading, setLoading] = useState(false)

  const [error, setError] =
    useState<string | null>(null)

  const [schema, setSchema] =
    useState<FormioSchema | null>(null)

  const [showJson, setShowJson] =
    useState(false)

  const handleGenerate = async () => {
    const trimmedPrompt = prompt.trim()

    if (!trimmedPrompt) {
      setError(
        'Please enter a prompt before generating.',
      )
      return
    }

    try {
      setLoading(true)
      setError(null)

      const body: GenerateFormRequest = {
        prompt: trimmedPrompt,
        theme,
      }

      const endpoint =
        mode === 'form'
          ? 'http://localhost:8000/api/v1/generate-form'
          : 'http://localhost:8000/api/v1/generate-page'

      const response = await fetch(endpoint, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(body),
      })

      if (!response.ok) {
        const payload = await response
          .json()
          .catch(() => null)

        const message =
          payload?.detail ??
          `Request failed with status ${response.status}`

        throw new Error(message)
      }

      const payload =
        (await response.json()) as FormioSchema

      setSchema(payload)

      setShowJson(false)
    } catch (requestError) {
      console.error(requestError)

      setError(
        requestError instanceof Error
          ? requestError.message
          : 'Generation failed.',
      )
    } finally {
      setLoading(false)
    }
  }

  const handleDownloadJson = () => {
    if (!schema) return

    const blob = new Blob(
      [JSON.stringify(schema, null, 2)],
      {
        type: 'application/json',
      },
    )

    const url = URL.createObjectURL(blob)

    const link = document.createElement('a')

    link.href = url

    link.download =
      mode === 'form'
        ? 'generated-form-schema.json'
        : 'generated-page-schema.json'

    document.body.appendChild(link)

    link.click()

    document.body.removeChild(link)

    URL.revokeObjectURL(url)
  }

  return (
    <main
      style={{
        height: '100vh',
        display: 'flex',
        overflow: 'hidden',
        background: '#f8fafc',
      }}
    >
      {/* LEFT SIDE */}
      <section
        style={{
          flex: 1,
          overflowY: 'auto',
          padding: '24px',
        }}
      >
        {!schema ? (
          <div className="d-flex align-items-center justify-content-center h-100 text-center">
            <div>
              <h1 className="fw-bold mb-3">
                AI Form.io Generator
              </h1>

              <p className="text-muted">
                Generate beautiful forms and static
                pages using AI.
              </p>
            </div>
          </div>
        ) : (
          <div className="d-flex flex-column gap-3">
            {/* TOP BAR */}
            <div className="d-flex align-items-center justify-content-between">
              <div>
                <h4 className="mb-0 fw-semibold">
                  {mode === 'form'
                    ? 'Generated Form'
                    : 'Generated Page'}
                </h4>
              </div>

              <div className="d-flex gap-2">
                <button
                  className="btn btn-outline-secondary btn-sm"
                  onClick={() =>
                    setShowJson((prev) => !prev)
                  }
                >
                  {showJson
                    ? 'Hide JSON'
                    : 'View JSON'}
                </button>

                <button
                  className="btn btn-primary btn-sm"
                  onClick={handleDownloadJson}
                >
                  Download JSON
                </button>
              </div>
            </div>

            {/* CONTENT */}
            <div
              className="bg-white border rounded-4 shadow-sm p-4"
              style={{
                minHeight: 'calc(100vh - 120px)',
              }}
            >
              {showJson ? (
                <pre
                  className="bg-dark text-light rounded-4 p-4"
                  style={{
                    fontSize: '0.85rem',
                    overflowX: 'auto',
                  }}
                >
                  {JSON.stringify(schema, null, 2)}
                </pre>
              ) : (
                <FormPreview schema={schema} />
              )}
            </div>
          </div>
        )}
      </section>

      {/* RIGHT SIDE */}
      <aside
        style={{
          width: '420px',
          borderLeft: '1px solid #e5e7eb',
          background: '#ffffff',
          height: '100vh',
          overflowY: 'auto',
          flexShrink: 0,
        }}
      >
        <div className="p-3 h-100 d-flex flex-column">
          {/* MODE SWITCH */}
          <div className="mb-3">
            <div className="d-flex gap-2">
              <label
                className={`btn btn-sm ${
                  mode === 'form'
                    ? 'btn-primary'
                    : 'btn-outline-primary'
                }`}
              >
                <input
                  type="radio"
                  className="d-none"
                  checked={mode === 'form'}
                  onChange={() => setMode('form')}
                />
                Form
              </label>

              <label
                className={`btn btn-sm ${
                  mode === 'page'
                    ? 'btn-primary'
                    : 'btn-outline-primary'
                }`}
              >
                <input
                  type="radio"
                  className="d-none"
                  checked={mode === 'page'}
                  onChange={() => setMode('page')}
                />
                Static Page
              </label>
            </div>
          </div>

          <PromptPanel
            prompt={prompt}
            loading={loading}
            error={error}
            theme={theme}
            onPromptChange={setPrompt}
            onThemeChange={(value) =>
              setTheme(value as ThemeOption)
            }
            onGenerate={handleGenerate}
          />
        </div>
      </aside>
    </main>
  )
}

export default App