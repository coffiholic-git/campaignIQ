import { CHANNELS, Field, Form, Select } from '../ui'

export default function CampaignForm({ initial = {}, submit, onSave, resetOnSuccess }) {
  return (
    <Form submit={submit} resetOnSuccess={resetOnSuccess}
      onSubmit={(v) => onSave({ ...v, budget: Number(v.budget), end_date: v.end_date || null })}>
      <Field label="Name"><input name="name" required maxLength={150} defaultValue={initial.name} /></Field>
      <Field label="Channel"><Select name="channel" options={CHANNELS} defaultValue={initial.channel} /></Field>
      <Field label="Status"><Select name="status" options={['draft', 'active', 'paused', 'completed']} defaultValue={initial.status} /></Field>
      <Field label="Budget (₹)"><input name="budget" type="number" min="0" step="0.01" required defaultValue={initial.budget ?? 0} /></Field>
      <Field label="Start date"><input name="start_date" type="date" required defaultValue={initial.start_date} /></Field>
      <Field label="End date (optional)"><input name="end_date" type="date" defaultValue={initial.end_date || ''} /></Field>
      <Field label="Objective"><input name="objective" maxLength={1000} defaultValue={initial.objective} /></Field>
    </Form>
  )
}
