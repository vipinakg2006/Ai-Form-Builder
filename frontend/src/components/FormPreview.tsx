import { Form } from '@formio/react'
import type { FormioSchema } from '../types/form'

type FormPreviewProps = {
  schema: FormioSchema
}

export function FormPreview({ schema }: FormPreviewProps) {
  return (
    <div className="flex h-full flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
      <div className="mb-4">
        <h1 className="text-2xl font-semibold text-slate-900">Form Preview</h1>
        <p className="mt-1 text-sm text-slate-500">
          Fill and submit to see generated JSON in browser console.
        </p>
      </div>

      <div className="min-h-0 flex-1 overflow-y-auto rounded-xl border border-slate-200 bg-slate-50 p-4">
        <Form
          src={schema}
          onSubmit={(submission) => {
            console.log('Submitted form data:', submission?.data ?? submission)
          }}
        />
      </div>
    </div>
  )
}
