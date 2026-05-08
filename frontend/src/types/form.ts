export type FormioSchema = {
  title?: string
  type: 'form'
  display?: 'form' | 'wizard'
  components: any[]
  [key: string]: any
}