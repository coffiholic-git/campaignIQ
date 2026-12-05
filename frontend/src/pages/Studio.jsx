import { useState } from 'react'
import { api } from '../api'
import { Field, Form, Select } from '../ui'

export default function Studio() {
  const [content, setContent] = useState('')
  const [copied, setCopied] = useState('')
  return (
    <>
      <h1>Content studio</h1>
      <section className="card">
        <p className="muted">Your brief is sent to Groq. Review the output for accuracy before publishing it.</p>
        <Form submit="Generate content" onSubmit={async (body) => {
          setContent(''); setCopied('')
          setContent((await api('/ai/content', { method: 'POST', body })).content)
        }}>
          <Field label="Content type"><Select name="content_type" options={['email', 'social_post', 'ad_copy', 'blog_outline']} /></Field>
          <Field label="Tone"><Select name="tone" options={['professional', 'friendly', 'playful', 'urgent']} /></Field>
          <Field label="Product or offer"><textarea name="product" required minLength={2} maxLength={500} rows={3} /></Field>
          <Field label="Target audience"><textarea name="audience" required minLength={2} maxLength={300} rows={3} /></Field>
          <Field label="Extra instructions"><textarea name="extra" maxLength={500} rows={3} /></Field>
        </Form>
      </section>
      {content && (
        <section className="card">
          <h2>Draft</h2>
          <pre>{content}</pre>
          <button onClick={() => navigator.clipboard.writeText(content).then(
            () => setCopied('Copied'), () => setCopied('Copy failed; select the text instead'))}>Copy</button>
          <span className="muted"> {copied}</span>
        </section>
      )}
    </>
  )
}
