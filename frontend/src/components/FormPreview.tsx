import { Form } from '@formio/react'
import type { FormioSchema } from '../types/form'

type FormPreviewProps = {
  schema: FormioSchema
}

export function FormPreview({ schema }: FormPreviewProps) {
  return (
    <div className="card shadow-sm w-100 h-100">
      <div className="card-body d-flex flex-column">
        <div className="mb-3">
          <h1 className="h4 mb-1">Form Preview</h1>
          <p className="text-muted mb-0">
          Fill and submit to see generated JSON in browser console.
          </p>
        </div>

        <div className="border rounded-3 bg-light p-3 form-preview-scroller">
          <Form
            src={schema}
            onSubmit={(submission) => {
              console.log('Submitted form data:', submission?.data ?? submission)
            }}
          />
        </div>
      </div>
    </div>
  )
}
