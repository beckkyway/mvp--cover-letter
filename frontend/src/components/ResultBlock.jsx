import { useState } from 'react'

function ResultBlock({ title, content, asList = false }) {
  const [copied, setCopied] = useState(false)

  const textForCopy = asList ? content.join(', ') : content

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(textForCopy)
      setCopied(true)
      setTimeout(() => setCopied(false), 1500)
    } catch {
      setCopied(false)
    }
  }

  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 shadow-card">
      <div className="mb-3 flex items-start justify-between gap-3">
        <h3 className="text-base font-bold text-slate-800">{title}</h3>
        <button
          onClick={handleCopy}
          className="rounded-md border border-slate-300 px-3 py-1 text-xs font-semibold text-slate-700 transition hover:border-brand-500 hover:text-brand-600"
          type="button"
        >
          {copied ? 'Copied' : 'Copy'}
        </button>
      </div>

      {asList ? (
        <ul className="list-inside list-disc space-y-1 text-sm leading-relaxed text-slate-700">
          {content.map((item, index) => (
            <li key={`${item}-${index}`}>{item}</li>
          ))}
        </ul>
      ) : (
        <p className="whitespace-pre-wrap text-sm leading-relaxed text-slate-700">{content}</p>
      )}
    </section>
  )
}

export default ResultBlock
