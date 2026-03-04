import { useState } from 'react'
import axios from 'axios'
import Form from './components/Form'
import ResultBlock from './components/ResultBlock'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

function App() {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [progressLabel, setProgressLabel] = useState('')
  const [globalCopied, setGlobalCopied] = useState(false)

  const buildResultText = (payload) => {
    const skills = Array.isArray(payload?.relevant_skills) ? payload.relevant_skills.join(', ') : ''
    return [
      'Cover Letter',
      payload?.cover_letter || '',
      '',
      'About Me Section',
      payload?.about_me || '',
      '',
      'Relevant Skills',
      skills,
    ].join('\n')
  }

  const handleCopyAll = async () => {
    if (!result) return
    try {
      await navigator.clipboard.writeText(buildResultText(result))
      setGlobalCopied(true)
      setTimeout(() => setGlobalCopied(false), 1500)
    } catch {
      setGlobalCopied(false)
    }
  }

  const handleDownload = () => {
    if (!result) return
    const text = buildResultText(result)
    const blob = new Blob([text], { type: 'text/plain;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = 'ai-job-assistant-result.txt'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    URL.revokeObjectURL(url)
  }

  const handleGenerate = async ({ resumeFile, jobDescription }) => {
    setLoading(true)
    setError('')
    setProgressLabel('Parsing resume...')
    let isSuccess = false

    const formData = new FormData()
    formData.append('resume_file', resumeFile)
    formData.append('job_description', jobDescription)
    const stepTimer = setTimeout(() => {
      setProgressLabel('Generating tailored content...')
    }, 700)

    try {
      const response = await axios.post(`${API_BASE_URL}/generate`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      })
      setResult(response.data)
      setProgressLabel('Completed')
      isSuccess = true
    } catch (apiError) {
      const detail = apiError?.response?.data?.detail
      setError(detail || 'Failed to generate content. Please try again.')
      setResult(null)
      setProgressLabel('')
    } finally {
      clearTimeout(stepTimer)
      setLoading(false)
      if (isSuccess) {
        setTimeout(() => setProgressLabel(''), 800)
      }
    }
  }

  return (
    <main className="mx-auto min-h-screen w-full max-w-4xl px-4 py-12">
      <div className="mx-auto rounded-2xl border border-slate-200 bg-white/90 p-6 shadow-card backdrop-blur md:p-8">
        <header className="mb-6">
          <h1 className="text-2xl font-extrabold tracking-tight text-slate-900">AI Job Assistant</h1>
          <p className="mt-2 text-sm text-slate-600">
            Upload your resume and paste a vacancy description to get tailored job application content.
          </p>
        </header>

        <Form onGenerate={handleGenerate} loading={loading} loadingLabel={progressLabel || 'Generating...'} />

        {loading && (
          <div className="mt-4 rounded-lg border border-brand-100 bg-brand-50 px-4 py-3 text-sm text-brand-700">
            {progressLabel || 'Processing...'}
          </div>
        )}

        {error && (
          <div className="mt-5 rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>
        )}
      </div>

      {result && (
        <section className="mt-8 space-y-4">
          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-semibold text-slate-700 transition hover:border-brand-500 hover:text-brand-600"
              onClick={handleCopyAll}
            >
              {globalCopied ? 'Copied all' : 'Copy all'}
            </button>
            <button
              type="button"
              className="rounded-md border border-slate-300 bg-white px-3 py-2 text-sm font-semibold text-slate-700 transition hover:border-brand-500 hover:text-brand-600"
              onClick={handleDownload}
            >
              Download .txt
            </button>
          </div>
          <ResultBlock title="Cover Letter" content={result.cover_letter} />
          <ResultBlock title="About Me Section" content={result.about_me} />
          <ResultBlock title="Relevant Skills" content={result.relevant_skills} asList />
        </section>
      )}
    </main>
  )
}

export default App
