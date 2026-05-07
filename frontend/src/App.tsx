import { useState } from 'react'
import { FormPreview } from './components/FormPreview'
import { PromptPanel } from './components/PromptPanel'
import type { FormioSchema } from './types/form'

const DEFAULT_SCHEMA: FormioSchema = {
  display: 'form',
  components: [
    {
      type: 'textfield',
      key: 'fullName',
      label: 'Full Name',
      input: true,
      placeholder: 'Enter your full name',
    },
    {
      type: 'email',
      key: 'email',
      label: 'Email',
      input: true,
      placeholder: 'Enter your email',
    },
    {
      type: 'textarea',
      key: 'notes',
      label: 'Notes',
      input: true,
      placeholder: 'Add any notes',
    },
    {
      type: 'button',
      key: 'submit',
      label: 'Submit',
      input: true,
      action: 'submit',
      theme: 'primary',
    },
  ],
}

type GenerateFormResponse = {
  schema: FormioSchema
}

function App() {
  const [prompt, setPrompt] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)
  const [schema, setSchema] = useState<FormioSchema>(DEFAULT_SCHEMA)

  const handleGenerateForm = async () => {
    const trimmedPrompt = prompt.trim()
    if (!trimmedPrompt) {
      setError('Please enter a prompt before generating the form.')
      return
    }

    try {
      setLoading(true)
      setError(null)

      const response = await fetch('http://localhost:8000/api/v1/generate-form', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ prompt: trimmedPrompt }),
      })

      if (!response.ok) {
        throw new Error(`Request failed with status ${response.status}`)
      }

      const payload = (await response.json()) as GenerateFormResponse
      // if (payload?.schema?.display !== 'form' || !Array.isArray(payload?.schema?.components)) {
      //   throw new Error('Backend returned an invalid Form.io schema.')
      // }

      setSchema(payload.schema)
    } catch (requestError) {
      console.error(requestError)
      setError('Failed to generate form. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <main className="min-vh-100 py-3 py-md-4">
      <div className="container-fluid app-shell">
        <div className="row g-3 g-md-4 min-vh-100">
          <section className="col-12 split-left d-flex">
          <FormPreview schema={schema} />
          </section>
          <aside className="col-12 split-right d-flex">
          <PromptPanel
            prompt={prompt}
            loading={loading}
            error={error}
            onPromptChange={setPrompt}
            onGenerate={handleGenerateForm}
          />
          </aside>
        </div>
      </div>
    </main>
  )
}

export default App
