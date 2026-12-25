import { useEffect, useRef, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

const API = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '')
const DEFAULT_MESSAGE = {
  role: 'assistant',
  text: 'Hi, I’m Ramu (Offline Mode). Ask any 5th or 6th semester syllabus question (e.g. "What subjects are in 5th semester?" or "What is in Module 3 of BCS502?") or a symbolic query such as `prepared(Shantanu, AI)` — I answer completely offline using verified local facts and rules.',
}

const SUGGESTIONS = [
  'What is A* search?',
  'What is BFS?',
  'What is forward chaining?',
  'What is backward chaining?',
  'What is resolution?',
  'What is TCP and UDP?',
  'What is a Turing machine?',
  'What is Docker and Kubernetes?',
  'How do Android intents work?',
  'What are the experiments in BCSL504?',
  'What subjects are in 5th semester?',
  'What is in Module 3 of BCS502?',
  'Compare 5th and 6th semester',
]

function readList(key) {
  const value = localStorage.getItem(key)
  return value ? JSON.parse(value) : []
}

function escapeXml(value) {
  return String(value).replace(/[&<>"']/g, character => ({
    '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;',
  }[character]))
}

function buildProofSvg(explanation, title) {
  const width = 900
  const cardHeight = 84
  const gap = 34
  const height = Math.max(180, 36 + explanation.length * (cardHeight + gap))
  const nodes = explanation.map((step, index) => {
    const top = 24 + index * (cardHeight + gap)
    const heading = step.type === 'rule' ? `Rule: ${step.rule}` : 'Known fact'
    const detail = step.type === 'rule'
      ? `Conclusion: ${JSON.stringify(step.conclusion)}`
      : `Fact: ${JSON.stringify(step.statement)}`
    return `<g><rect x="70" y="${top}" width="760" height="${cardHeight}" rx="14" fill="#ffffff" stroke="#cbd5e1"/><text x="94" y="${top + 31}" font-size="18" font-weight="700" fill="#174f3e">${escapeXml(heading)}</text><text x="94" y="${top + 60}" font-size="14" fill="#334155">${escapeXml(detail)}</text></g>`
  }).join('')
  const links = explanation.slice(1).map((_, index) => {
    const start = 24 + index * (cardHeight + gap) + cardHeight
    const end = start + gap
    return `<path d="M450 ${start} L450 ${end}" stroke="#258568" stroke-width="2" marker-end="url(#arrow)"/>`
  }).join('')
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}"><rect width="100%" height="100%" fill="#f4f6f9"/><text x="70" y="18" font-size="13" fill="#64748b">${escapeXml(title)}</text><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="#258568"/></marker></defs>${links}${nodes}</svg>`
}

function shuffled(items) {
  const result = [...items]
  for (let index = result.length - 1; index > 0; index -= 1) {
    const swapIndex = Math.floor(Math.random() * (index + 1))
    const current = result[index]
    result[index] = result[swapIndex]
    result[swapIndex] = current
  }
  return result
}

const INTENT_COLORS = {
  definition: '#1d4ed8',
  syllabus_list: '#166534',
  module_query: '#7c3aed',
  experiment_query: '#b45309',
  comparison: '#be185d',
  rule_question: '#0f766e',
  objectives_outcomes: '#4338ca',
  fact_question: '#0f172a',
  why: '#0f766e',
  unknown: '#64748b',
}

const STATUS_COLORS = {
  proved: '#166534',
  not_proved: '#b91c1c',
  follow_up: '#b45309',
  starter: '#64748b',
  unknown: '#64748b',
}

function statusLabel(status) {
  const labels = {
    proved: 'Verified',
    not_proved: 'Not verified',
    follow_up: 'More info needed',
    starter: 'Starter engine',
    unknown: 'Unknown',
  }
  return labels[status] || status
}

export default function App() {
  const [messages, setMessages] = useState(() => readList('ramu-phase2-messages').length
    ? readList('ramu-phase2-messages')
    : [DEFAULT_MESSAGE])
  const [conversations, setConversations] = useState(() => readList('ramu-phase2-conversations'))
  const [savedAnswers, setSavedAnswers] = useState(() => readList('ramu-phase2-saved'))
  const [studyFiles, setStudyFiles] = useState(() => readList('ramu-phase2-files'))
  const [flashcards, setFlashcards] = useState(() => readList('ramu-phase2-flashcards'))
  const [sessionId, setSessionId] = useState(null)
  const [strategy, setStrategy] = useState('backward')
  const [page, setPage] = useState('chat')
  const [theme, setTheme] = useState(() => localStorage.getItem('ramu-phase2-theme') || 'light')
  const [input, setInput] = useState('')
  const [flashcardQuestion, setFlashcardQuestion] = useState('')
  const [flashcardAnswer, setFlashcardAnswer] = useState('')
  const [reviewIndex, setReviewIndex] = useState(0)
  const [revealed, setRevealed] = useState(false)
  const [fileSearch, setFileSearch] = useState('')
  const [fileError, setFileError] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const bottom = useRef(null)
  const filePicker = useRef(null)

  useEffect(() => {
    const storedSessionId = localStorage.getItem('ramu-phase2-session')
    if (storedSessionId) setSessionId(storedSessionId)
  }, [])

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    localStorage.setItem('ramu-phase2-theme', theme)
  }, [theme])

  useEffect(() => {
    localStorage.setItem('ramu-phase2-messages', JSON.stringify(messages))
  }, [messages])

  useEffect(() => {
    localStorage.setItem('ramu-phase2-conversations', JSON.stringify(conversations))
  }, [conversations])

  useEffect(() => {
    const firstQuestion = messages.find(message => message.role === 'user')?.text
    if (!sessionId || !firstQuestion) return
    const conversation = {
      id: sessionId,
      title: firstQuestion.slice(0, 80),
      messages,
      updatedAt: new Date().toISOString(),
    }
    setConversations(current => [
      conversation,
      ...current.filter(item => item.id !== sessionId),
    ])
  }, [messages, sessionId])

  useEffect(() => {
    localStorage.setItem('ramu-phase2-saved', JSON.stringify(savedAnswers))
  }, [savedAnswers])

  useEffect(() => {
    localStorage.setItem('ramu-phase2-files', JSON.stringify(studyFiles))
  }, [studyFiles])

  useEffect(() => {
    localStorage.setItem('ramu-phase2-flashcards', JSON.stringify(flashcards))
  }, [flashcards])

  useEffect(() => {
    if (sessionId) localStorage.setItem('ramu-phase2-session', sessionId)
    else localStorage.removeItem('ramu-phase2-session')
  }, [sessionId])

  async function send(event) {
    event?.preventDefault()
    const message = input.trim()
    if (!message || busy) return
    setInput('')
    setError('')
    setMessages(current => [...current, { role: 'user', text: message }])
    setBusy(true)
    try {
      const response = await fetch(`${API}/api/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, message, strategy }),
      })
      const data = await response.json()
      if (!response.ok) throw new Error(data.detail || 'The chatbot could not answer that question.')
      setSessionId(data.session_id)
      const answer = data.follow_up || data.answer || 'No verified answer is available.'
      const assistantMessage = {
        role: 'assistant', text: answer, intent: data.intent, status: data.status,
        explanation: Array.isArray(data.explanation) ? data.explanation : [],
      }
      setMessages(current => [...current, assistantMessage])
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not reach the local chatbot. Start the backend and try again.')
    } finally {
      setBusy(false)
      requestAnimationFrame(() => bottom.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }))
    }
  }

  function reset() {
    setSessionId(null)
    setError('')
    setMessages([DEFAULT_MESSAGE])
    setPage('chat')
  }

  function saveAnswer(message) {
    const saved = { id: `${Date.now()}`, text: message.text, savedAt: new Date().toISOString() }
    const next = [saved, ...savedAnswers.filter(item => item.text !== message.text)]
    setSavedAnswers(next)
  }

  function openConversation(conversation) {
    setSessionId(conversation.id)
    setMessages(conversation.messages)
    setPage('chat')
    setError('')
  }

  function deleteConversation(conversationId) {
    setConversations(current => current.filter(item => item.id !== conversationId))
    if (sessionId === conversationId) {
      setSessionId(null)
      setMessages([DEFAULT_MESSAGE])
    }
  }

  function addFlashcard(event) {
    event.preventDefault()
    const question = flashcardQuestion.trim()
    const answer = flashcardAnswer.trim()
    if (!question || !answer) return
    setFlashcards(current => [
      { id: crypto.randomUUID(), question, answer, createdAt: new Date().toISOString() },
      ...current,
    ])
    setFlashcardQuestion('')
    setFlashcardAnswer('')
    setReviewIndex(0)
    setRevealed(false)
  }

  function rateAnswer(messageIndex, rating) {
    setMessages(current => current.map((message, index) =>
      index === messageIndex ? { ...message, rating } : message,
    ))
  }

  async function importStudyFiles(event) {
    const selected = Array.from(event.target.files || [])
    event.target.value = ''
    setFileError('')
    let storedCharacters = studyFiles.reduce((total, file) => total + file.text.length, 0)
    const additions = []
    try {
      for (const file of selected) {
        const extension = file.name.split('.').pop()?.toLowerCase()
        if (!['txt', 'md', 'csv', 'json'].includes(extension)) {
          setFileError(`${file.name} is not a supported text, Markdown, CSV, or JSON file.`)
          continue
        }
        if (file.size > 512 * 1024) {
          setFileError(`${file.name} is larger than the 512 KB per-file limit.`)
          continue
        }
        const text = (await file.text()).trim()
        if (!text) {
          setFileError(`${file.name} does not contain readable text.`)
          continue
        }
        if (storedCharacters + text.length > 400_000) {
          setFileError('The local study-file library has reached its storage limit.')
          break
        }
        additions.push({
          id: crypto.randomUUID(),
          name: file.name,
          text,
          addedAt: new Date().toISOString(),
        })
        storedCharacters += text.length
      }
      if (additions.length) setStudyFiles(current => [...additions, ...current])
    } catch (problem) {
      setFileError(problem instanceof Error ? problem.message : 'Could not read the selected files.')
    }
  }

  async function copyAnswer(text) {
    try {
      await navigator.clipboard.writeText(text)
    } catch (copyError) {
      setError(copyError instanceof Error ? copyError.message : 'Clipboard access is unavailable.')
    }
  }

  function downloadProof(message, format) {
    const blob = new Blob([buildProofSvg(message.explanation, message.text)], { type: 'image/svg+xml;charset=utf-8' })
    const url = URL.createObjectURL(blob)
    if (format === 'svg') {
      const link = document.createElement('a')
      link.href = url
      link.download = 'ramu-proof.svg'
      link.click()
      URL.revokeObjectURL(url)
      return
    }
    const image = new Image()
    image.onload = () => {
      const canvas = document.createElement('canvas')
      canvas.width = image.width * 2
      canvas.height = image.height * 2
      const context = canvas.getContext('2d')
      if (!context) {
        URL.revokeObjectURL(url)
        setError('Could not create the proof image in this browser.')
        return
      }
      context.scale(2, 2)
      context.drawImage(image, 0, 0)
      canvas.toBlob(png => {
        URL.revokeObjectURL(url)
        if (!png) {
          setError('Could not export the proof image.')
          return
        }
        const pngUrl = URL.createObjectURL(png)
        const link = document.createElement('a')
        link.href = pngUrl
        link.download = 'ramu-proof.png'
        link.click()
        URL.revokeObjectURL(pngUrl)
      }, 'image/png')
    }
    image.onerror = () => {
      URL.revokeObjectURL(url)
      setError('Could not render the proof image.')
    }
    image.src = url
  }

  function downloadConversation() {
    const transcript = messages.map(message =>
      `${message.role === 'assistant' ? 'Ramu' : 'You'}: ${message.text}`,
    ).join('\n\n')
    const url = URL.createObjectURL(new Blob([transcript], { type: 'text/plain;charset=utf-8' }))
    const link = document.createElement('a')
    link.href = url
    link.download = 'ramu-conversation.txt'
    link.click()
    URL.revokeObjectURL(url)
  }

  const matchingFiles = studyFiles.map(file => {
    const searchTerm = fileSearch.trim().toLocaleLowerCase()
    const position = searchTerm ? file.text.toLocaleLowerCase().indexOf(searchTerm) : 0
    if (position < 0) return null
    const start = Math.max(0, position - 90)
    return {
      ...file,
      excerpt: `${start ? '…' : ''}${file.text.slice(start, start + 260)}${start + 260 < file.text.length ? '…' : ''}`,
    }
  }).filter(Boolean)

  const markdownComponents = {
    h2: ({ children }) => <h2>{children}</h2>,
    h3: ({ children }) => <h3>{children}</h3>,
    h4: ({ children }) => <h4>{children}</h4>,
    pre: ({ children }) => <pre>{children}</pre>,
    table: ({ children }) => <div className="markdown-table-wrap"><table>{children}</table></div>,
  }

  return (
    <main className="shell">
      <aside className="sidebar">
        <div className="brand-lockup">
          <div className="brand-mark">R</div>
          <div className="brand-copy">
            <div className="brand-name">Ramu</div>
            <div className="brand-caption">OFFLINE STUDY CHATBOT</div>
          </div>
        </div>
        <div className="side-rule" />
        <nav className="side-nav" aria-label="Workspace">
          <div className="side-label">WORKSPACE</div>
          <button className={`side-link ${page === 'chat' ? 'active' : ''}`} aria-current={page === 'chat' ? 'page' : undefined} type="button" onClick={() => setPage('chat')}>Chat</button>
          <button className={`side-link ${page === 'history' ? 'active' : ''}`} aria-current={page === 'history' ? 'page' : undefined} type="button" onClick={() => setPage('history')}><span>◷</span> Chat history ({conversations.length})</button>
          <button className={`side-link ${page === 'saved' ? 'active' : ''}`} aria-current={page === 'saved' ? 'page' : undefined} type="button" onClick={() => setPage('saved')}><span>☆</span> Saved answers ({savedAnswers.length})</button>
          <button className={`side-link ${page === 'flashcards' ? 'active' : ''}`} aria-current={page === 'flashcards' ? 'page' : undefined} type="button" onClick={() => setPage('flashcards')}><span>▣</span> Flashcards ({flashcards.length})</button>
          <button className={`side-link ${page === 'files' ? 'active' : ''}`} aria-current={page === 'files' ? 'page' : undefined} type="button" onClick={() => setPage('files')}><span>▱</span> Study files ({studyFiles.length})</button>
        </nav>
        <div className="sidebar-note">Answers come from a local knowledge base and rules.</div>
        <div className="sidebar-foot"><span className="status-dot" /> No AI API connection</div>
      </aside>

      <section className="main-panel">
        <header className="topbar">
          <div><div className="eyebrow">PHASE 2 · KNOWLEDGE-BASED AGENT</div><h1>{page === 'chat' ? 'Study chat' : page === 'saved' ? 'Saved answers' : page === 'history' ? 'Chat history' : page === 'flashcards' ? 'Flashcards' : 'Study files'}</h1></div>
          <div className="topbar-actions">
            {page === 'chat' && <label className="strategy-picker" htmlFor="reasoning-strategy">
              <span>Reasoning</span>
              <select id="reasoning-strategy" value={strategy} onChange={event => setStrategy(event.target.value)}>
                <option value="backward">Backward chaining</option>
                <option value="forward">Forward chaining</option>
                <option value="resolution">Resolution</option>
              </select>
            </label>}
            <button type="button" className="new-chat" onClick={() => setTheme(current => current === 'light' ? 'dark' : 'light')}>{theme === 'light' ? 'Dark theme' : 'Light theme'}</button>
            {page === 'chat' && <button type="button" className="new-chat" onClick={downloadConversation}>Export chat</button>}
            <button type="button" className="new-chat" onClick={reset}>＋ <span>New chat</span></button>
          </div>
        </header>
        {page === 'chat' ? (
          <div className="chat-area">
            <div className="welcome-card">
              <div className="welcome-icon">✦</div>
              <div>
                <strong>Offline answers with proof</strong>
                <p>Ask 5th/6th semester syllabus questions, CS concepts, or symbolic <code>predicate(argument)</code> queries. All answers come from verified local facts and rules with zero internet required.</p>
              </div>
            </div>
            <div className="suggestion-chips">
              {SUGGESTIONS.map(suggestion => (
                <button type="button" className="suggestion-chip" key={suggestion} onClick={() => setInput(suggestion)}>{suggestion}</button>
              ))}
            </div>
            <div className="messages" aria-live="polite">
              {messages.map((item, index) => {
                const isUser = item.role === 'user'
                const showActions = isUser === false && index > 0 && item.status !== 'starter'
                const statusColor = STATUS_COLORS[item.status] || STATUS_COLORS.unknown
                const intentColor = INTENT_COLORS[item.intent] || '#64748b'
                return (
                  <article className={`message-row ${isUser ? 'you' : 'assistant'}`} key={`${index}-${item.text}`}>
                    <div className="msg-avatar">{isUser ? 'You' : 'R'}</div>
                    <div className="message-content">
                      <div className="message-meta">
                        {isUser ? 'You' : 'Ramu'}
                        {isUser === false && item.intent && <span className="intent-chip" style={{ background: `rgba(${hexToRgb(intentColor)}, 0.12)`, color: intentColor }}>{item.intent.replaceAll('_', ' ')}</span>}
                        {isUser === false && <span className="status-badge" style={{ background: `rgba(${hexToRgb(statusColor)}, 0.12)`, color: statusColor }}>{statusLabel(item.status)}</span>}
                      </div>
                      <div className={`msg-bubble ${item.status === 'starter' ? 'starter' : ''}`}>
                        {isUser
                          ? item.text
                          : <div className="markdown-body"><ReactMarkdown remarkPlugins={[remarkGfm]} components={markdownComponents}>{item.text}</ReactMarkdown></div>}
                      </div>
                      {isUser === false && item.explanation?.length > 0 && (
                        <details className="why-panel" open={false}>
                          <summary>Why this answer?</summary>
                          <ol>{item.explanation.map((step, i) => (
                            <li key={i}>
                              {step.type === 'rule'
                                ? <span><strong>Rule: </strong>{step.rule}<br /><strong>Conclusion: </strong>{JSON.stringify(step.conclusion)}</span>
                                : <span><strong>Fact: </strong>{JSON.stringify(step.statement)}</span>}
                            </li>
                          ))}</ol>
                        </details>
                      )}
                      {showActions && <div className="message-actions">
                        <button type="button" onClick={() => copyAnswer(item.text)}>Copy</button>
                        <button type="button" onClick={() => saveAnswer(item)}>Save</button>
                        <button type="button" className={item.rating === 1 ? 'rating-on' : 'rating-off'} aria-label="Mark answer helpful" aria-pressed={item.rating === 1} onClick={() => rateAnswer(index, 1)}>Helpful</button>
                        <button type="button" className={item.rating === -1 ? 'rating-on' : 'rating-off'} aria-label="Mark answer not helpful" aria-pressed={item.rating === -1} onClick={() => rateAnswer(index, -1)}>Not helpful</button>
                        {item.explanation?.length > 0 && <><button type="button" onClick={() => downloadProof(item, 'svg')}>Proof SVG</button><button type="button" onClick={() => downloadProof(item, 'png')}>Proof PNG</button></>}
                      </div>}
                    </div>
                  </article>
                )
              })}
              {busy && <div className="typing"><span /><span /><span /> Checking local rules…</div>}
              {error && <div className="error-message">{error}</div>}
              <div ref={bottom} />
            </div>
          </div>
        ) : page === 'saved' ? <section className="saved-page">
          {savedAnswers.length ? savedAnswers.map(item => <article className="saved-answer" key={item.id}>
            <div className="markdown-body" style={{ whiteSpace: 'pre-wrap' }}>{item.text}</div>
            <small>Saved {new Date(item.savedAt).toLocaleString()}</small>
            <button type="button" className="new-chat" onClick={() => {
              const next = savedAnswers.filter(saved => saved.id !== item.id)
              setSavedAnswers(next)
            }}>Remove</button>
          </article>) : <div className="welcome-card"><div><strong>No saved answers yet</strong><p>Use Save under an answer to keep it here.</p></div></div>}
        </section> : page === 'history' ? <section className="saved-page">
            {conversations.length ? conversations.map(conversation => <article className="saved-answer" key={conversation.id}>
              <p><strong>{conversation.title}</strong></p>
              <small>Updated {new Date(conversation.updatedAt).toLocaleString()} · {conversation.messages.length} messages</small>
              <div className="message-actions">
                <button type="button" onClick={() => openConversation(conversation)}>Open</button>
                <button type="button" onClick={() => deleteConversation(conversation.id)}>Delete</button>
              </div>
            </article>) : <div className="welcome-card"><div><strong>No saved conversations yet</strong><p>Chats appear here after you send a question.</p></div></div>}
        </section> : page === 'files' ? <section className="saved-page">
            <div className="file-library-header">
              <div><strong>Local study files</strong><p>Text files stay in this browser and are searched locally. They are not sent to the chatbot.</p></div>
              <button type="button" className="new-chat" onClick={() => filePicker.current?.click()}>Add files</button>
              <input ref={filePicker} type="file" accept=".txt,.md,.csv,.json,text/plain,text/markdown,text/csv,application/json" multiple hidden onChange={importStudyFiles} />
            </div>
            <input className="file-search" value={fileSearch} onChange={event => setFileSearch(event.target.value)} placeholder="Search words in your local files" aria-label="Search local study files" />
            {fileError && <div className="error-message" role="alert">{fileError}</div>}
            {matchingFiles.length ? matchingFiles.map(file => <article className="saved-answer study-file-item" key={file.id}>
              <div><strong>{file.name}</strong><small>Added {new Date(file.addedAt).toLocaleDateString()}</small></div>
              <p>{file.excerpt}</p>
              <button type="button" className="new-chat" onClick={() => setStudyFiles(current => current.filter(item => item.id !== file.id))}>Remove</button>
            </article>) : <div className="welcome-card"><div><strong>{studyFiles.length ? 'No matching file content' : 'No local study files'}</strong><p>Add text, Markdown, CSV, or JSON files to search them offline.</p></div></div>}
        </section> : <section className="saved-page">
          <form className="flashcard-form" onSubmit={addFlashcard}>
            <label>Question or prompt<textarea value={flashcardQuestion} onChange={event => setFlashcardQuestion(event.target.value)} maxLength="500" required /></label>
            <label>Answer<textarea value={flashcardAnswer} onChange={event => setFlashcardAnswer(event.target.value)} maxLength="2000" required /></label>
            <button type="submit" className="new-chat" disabled={!flashcardQuestion.trim() || !flashcardAnswer.trim()}>Add flashcard</button>
          </form>
          {flashcards.length > 0 ? <>
            <div className="flashcard-review">
              <span className="eyebrow">CARD {reviewIndex + 1} OF {flashcards.length}</span>
              <div className="flashcard-face">{revealed ? flashcards[reviewIndex].answer : flashcards[reviewIndex].question}</div>
              <div className="message-actions">
                <button type="button" onClick={() => setRevealed(value => !value)}>{revealed ? 'Show question' : 'Reveal answer'}</button>
                <button type="button" onClick={() => { setReviewIndex(index => (index + flashcards.length - 1) % flashcards.length); setRevealed(false) }}>Previous</button>
                <button type="button" onClick={() => { setReviewIndex(index => (index + 1) % flashcards.length); setRevealed(false) }}>Next</button>
                <button type="button" onClick={() => { setFlashcards(current => shuffled(current)); setReviewIndex(0); setRevealed(false) }}>Shuffle</button>
              </div>
            </div>
            <h2 className="flashcard-list-title">Your cards</h2>
            {flashcards.map(card => <article className="saved-answer" key={card.id}>
              <p><strong>{card.question}</strong></p><p>{card.answer}</p>
              <button type="button" className="new-chat" onClick={() => {
                const next = flashcards.filter(item => item.id !== card.id)
                setFlashcards(next)
                setReviewIndex(index => next.length ? index % next.length : 0)
                setRevealed(false)
              }}>Remove</button>
            </article>)}
          </> : <div className="welcome-card"><div><strong>No flashcards yet</strong><p>Create cards from facts and rules your team has verified.</p></div></div>}
        </section>}
        {page === 'chat' && <form className="composer" onSubmit={send}>
          <textarea value={input} onChange={event => setInput(event.target.value)} onKeyDown={event => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); send() } }} placeholder="Ask a 5th/6th sem question or prepared(Shantanu, AI)…" aria-label="Your question" rows="1" maxLength="2000" />
          <button type="submit" disabled={!input.trim() || busy} aria-label="Send question">↑</button>
          <div className="composer-hint">Answers are limited to verified facts in the local knowledge base.</div>
        </form>}
      </section>
    </main>
  )
}

function hexToRgb(hex) {
  const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex)
  return result ? `${parseInt(result[1], 16)}, ${parseInt(result[2], 16)}, ${parseInt(result[3], 16)}` : '100, 116, 139'
}
