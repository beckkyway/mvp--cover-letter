import { useState } from 'react'

const MAX_FILE_SIZE_BYTES = 5 * 1024 * 1024

function Form({ onGenerate, loading, loadingLabel = 'Generating...' }) {
  const [resumeFile, setResumeFile] = useState(null)
  const [jobDescription, setJobDescription] = useState('')
  const [error, setError] = useState('')

  const handleSubmit = async (event) => {
    event.preventDefault()
    setError('')

    if (!resumeFile) {
      setError('Please upload your resume (PDF or DOCX).')
      return
    }

    if (resumeFile.size > MAX_FILE_SIZE_BYTES) {
      setError('File size exceeds 5MB limit.')
      return
    }

    if (!jobDescription.trim()) {
      setError('Please paste a job description.')
      return
    }

    await onGenerate({ resumeFile, jobDescription: jobDescription.trim() })
  }

  const handleFileChange = (event) => {
    const file = event.target.files?.[0]
    setError('')

    if (!file) {
      setResumeFile(null)
      return
    }

    const ext = file.name.split('.').pop()?.toLowerCase()
    if (!ext || !['pdf', 'docx'].includes(ext)) {
      setError('Only PDF and DOCX files are supported.')
      setResumeFile(null)
      return
    }

    setResumeFile(file)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div>
        <label className="mb-2 block text-sm font-semibold text-slate-700">Upload Resume (PDF / DOCX)</label>
        <input
          type="file"
          accept=".pdf,.docx"
          onChange={handleFileChange}
          className="block w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm file:mr-3 file:rounded-md file:border-0 file:bg-brand-100 file:px-3 file:py-2 file:font-semibold file:text-brand-700 hover:file:bg-brand-50"
          disabled={loading}
        />
      </div>

      <div>
        <label className="mb-2 block text-sm font-semibold text-slate-700">Job Description</label>
        <textarea
          value={jobDescription}
          onChange={(event) => setJobDescription(event.target.value)}
          rows={8}
          placeholder="Paste job description here..."
          className="w-full rounded-lg border border-slate-300 px-3 py-2 text-sm shadow-inner focus:border-brand-500 focus:outline-none"
          disabled={loading}
        />
      </div>

      {error && <p className="text-sm text-red-600">{error}</p>}

      <button
        type="submit"
        className="w-full rounded-lg bg-brand-600 px-4 py-2 font-semibold text-white transition hover:bg-brand-700 disabled:cursor-not-allowed disabled:opacity-70"
        disabled={loading}
      >
        {loading ? loadingLabel : 'Generate'}
      </button>
    </form>
  )
}

export default Form
