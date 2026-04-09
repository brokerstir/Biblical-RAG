import { useEffect, useState } from 'react'

function App() {
  const [message, setMessage] = useState<string>('Loading...')
  const [error, setError] = useState<string | null>(null)

  useEffect(() => {
    fetch('/api/')
      .then((res) => {
        if (!res.ok) throw new Error(`HTTP ${res.status}`)
        return res.json()
      })
      .then((data) => setMessage(data.message))
      .catch((err) => {
        setError(err.message)
        setMessage('Could not reach backend')
      })
  }, [])

  return (
    <div style={{ fontFamily: 'sans-serif', maxWidth: '600px', margin: '4rem auto', textAlign: 'center' }}>
      <h1>Biblical RAG</h1>
      <p>Backend says:</p>
      <pre style={{ background: '#f4f4f4', padding: '1rem', borderRadius: '8px', fontSize: '1.1rem' }}>
        {message}
      </pre>
      {error && <p style={{ color: 'red' }}>Error: {error}</p>}
    </div>
  )
}

export default App
