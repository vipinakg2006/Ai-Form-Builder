import { useState } from 'react'
import { FormPreview } from './components/FormPreview'
import { PromptPanel } from './components/PromptPanel'
import type { FormioSchema } from './types/form'

// ── Types ──────────────────────────────────────────────────────────────────

type ThemeOption =
  | 'default'
  | 'modern-blue'
  | 'modern-purple'
  | 'enterprise-dark'
  | 'soft-green'

type GenerateFormRequest = {
  prompt: string
  theme: ThemeOption
}

type GenerateFormResponse = {
  schema: FormioSchema
}

// ── App ────────────────────────────────────────────────────────────────────

function App() {
  const [prompt, setPrompt] = useState('')
  const [theme, setTheme] = useState<ThemeOption>('default')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // Start with no schema
  const [schema, setSchema] = useState<FormioSchema | null>(null)

  // Toggle JSON viewer
  const [showJson, setShowJson] = useState(false)

  const handleGenerateForm = async () => {
    const trimmedPrompt = prompt.trim()

    if (!trimmedPrompt) {
      setError('Please enter a prompt before generating the form.')
      return
    }

    try {
      setLoading(true)
      setError(null)

      const body: GenerateFormRequest = {
        prompt: trimmedPrompt,
        theme,
      }

      const response = await fetch(
        'http://localhost:8000/api/v1/generate-form',
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify(body),
        },
      )

      if (!response.ok) {
        const payload = await response.json().catch(() => null)

        const message =
          payload?.error?.message ??
          `Request failed with status ${response.status}`

        throw new Error(message)
      }

      const payload = (await response.json()) as GenerateFormResponse

      setSchema(payload.schema)
      setShowJson(false)
    } catch (requestError) {
      console.error(requestError)

      setError(
        requestError instanceof Error
          ? requestError.message
          : 'Failed to generate form. Please try again.',
      )
    } finally {
      setLoading(false)
    }
  }

  const handleDownloadJson = () => {
    if (!schema) return

    const blob = new Blob([JSON.stringify(schema, null, 2)], {
      type: 'application/json',
    })

    const url = URL.createObjectURL(blob)

    const link = document.createElement('a')
    link.href = url
    link.download = 'generated-form-schema.json'

    document.body.appendChild(link)
    link.click()

    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  return (
    <main className="min-vh-100 py-3 py-md-4">
      <div className="container-fluid app-shell">
        <div className="row g-3 g-md-4 min-vh-100">
          {/* LEFT SIDE */}
          <section className="col-12 split-left d-flex">
            <div className="w-100 h-100 rounded-4 border bg-white shadow-sm p-4 d-flex flex-column">
              {!schema ? (
                <div className="flex-grow-1 d-flex align-items-center justify-content-center text-center">
                  <div>
                    <h2 className="fw-bold mb-3">
                      AI Form Generator
                    </h2>

                    <p className="text-muted mb-0">
                      Generate modern Form.io schemas from prompts.
                    </p>
                  </div>
                </div>
              ) : (
                <>
                  {/* TOP ACTION BAR */}
                  <div className="d-flex align-items-center justify-content-between mb-3 flex-wrap gap-2">
                    <h5 className="mb-0 fw-semibold">
                      Generated Form
                    </h5>

                    <div className="d-flex gap-2">
                      <button
                        className="btn btn-outline-secondary btn-sm"
                        onClick={() => setShowJson((prev) => !prev)}
                      >
                        {showJson ? 'Hide JSON' : 'View JSON'}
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
                  <div className="flex-grow-1 overflow-auto">
                    {showJson ? (
                      <pre
                        className="bg-dark text-light rounded-4 p-3 h-100"
                        style={{
                          fontSize: '0.85rem',
                          minHeight: '500px',
                        }}
                      >
                        {JSON.stringify(schema, null, 2)}
                      </pre>
                    ) : (
                      <FormPreview schema={schema} />
                    )}
                  </div>
                </>
              )}
            </div>
          </section>

          {/* RIGHT SIDE */}
          <aside className="col-12 split-right d-flex">
            <PromptPanel
              prompt={prompt}
              loading={loading}
              error={error}
              theme={theme}
              onPromptChange={setPrompt}
              onThemeChange={(value) =>
                setTheme(value as ThemeOption)
              }
              onGenerate={handleGenerateForm}
            />
          </aside>
        </div>
      </div>
    </main>
  )
}

export default App