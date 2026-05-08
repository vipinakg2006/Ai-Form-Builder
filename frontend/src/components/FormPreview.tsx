import { Form } from '@formio/react'
import type { FormioSchema } from '../types/form'

type FormPreviewProps = {
  schema: FormioSchema
}

export function FormPreview({ schema }: FormPreviewProps) {
  return (
    <div className="h-100 overflow-auto">
      <div
        className="bg-white rounded-4 shadow-sm border p-4 mx-auto"
        style={{
          maxWidth: '1100px',
          minHeight: '100%',
        }}
      >
        <div className="mb-4">
          <h1 className="h3 fw-bold mb-1">
            {schema.title ?? 'Generated Form'}
          </h1>

          <p className="text-muted mb-0">
            Live Form.io Preview
          </p>
        </div>

        <Form
          form={schema}
          onSubmit={(submission) => {
            console.log(
              'Submitted form data:',
              submission?.data ?? submission,
            )
          }}
        />
      </div>
    </div>
  )
}