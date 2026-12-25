import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

const API = (import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000').replace(/\/$/, '')
const ACTIVE_SESSION = 'ramu-active-session'
const THEME_KEY = 'ramu-theme'
const NAV = [
  { id: 'home', label: 'Home', icon: '⌂' },
  { id: 'chat', label: 'AI Chat', icon: '◌' },
  { id: 'study', label: 'Notes & viva', icon: '≋' },
  { id: 'exam', label: 'Exam preparation', icon: '▤' },
  { id: 'diagram', label: 'Diagram maker', icon: '⌘' },
  { id: 'videos', label: 'Learning videos', icon: '▶' },
  { id: 'step', label: 'Step-by-step learning', icon: '↗' },
  { id: 'flashcards', label: 'Flashcards', icon: '▣' },
  { id: 'practice', label: 'Practice quiz', icon: '✓' },
  { id: 'code', label: 'Code explainer', icon: '</>' },
  { id: 'compare', label: 'Compare topics', icon: '⇄' },
  { id: 'saved', label: 'Saved items', icon: '☆' },
  { id: 'history', label: 'Chat history', icon: '◷' },
  { id: 'knowledge', label: 'Study files', icon: '▱' },
  { id: 'settings', label: 'Settings', icon: '⚙' },
]
const VIDEO_LANGUAGES = [
  ['en', 'English'], ['hi', 'Hindi'], ['bn', 'Bengali'], ['ta', 'Tamil'],
  ['te', 'Telugu'], ['kn', 'Kannada'], ['ml', 'Malayalam'], ['mr', 'Marathi'],
  ['gu', 'Gujarati'], ['ur', 'Urdu'], ['es', 'Spanish'], ['fr', 'French'],
]

async function api(path, options = {}) {
  let response
  try {
    response = await fetch(`${API}${path}`, {
      ...options,
      headers: { ...(options.body ? { 'Content-Type': 'application/json' } : {}), ...options.headers },
      body: options.body ? JSON.stringify(options.body) : undefined,
    })
  } catch {
    throw new Error("Can't reach Ramu. Check that the backend is running, then try again.")
  }
  const data = await response.json().catch(() => ({}))
  if (!response.ok) throw new Error(data.detail || 'That request failed. Please try again.')
  return data
}

function Icon({ children, className = '' }) { return <span aria-hidden="true" className={`icon ${className}`}>{children}</span> }

function Markdown({ children }) {
  return <div className="markdown"><ReactMarkdown remarkPlugins={[remarkGfm]} components={{
    a: ({ href, children: linkChildren, ...props }) => {
      const safe = typeof href === 'string' && /^(https?:|mailto:)/i.test(href)
      return safe ? <a href={href} target="_blank" rel="noreferrer noopener" {...props}>{linkChildren}</a> : <span>{linkChildren}</span>
    },
    pre: ({ children: code }) => <CodeBlock>{code}</CodeBlock>,
  }}>{String(children ?? '')}</ReactMarkdown></div>
}

function CodeBlock({ children }) {
  const codeRef = useRef(null)
  const [copied, setCopied] = useState(false)
  const codeNode = Array.isArray(children) ? children[0] : children
  const source = String(codeNode?.props?.children ?? '')
  const language = String(codeNode?.props?.className || '').match(/language-([\w+#-]+)/)?.[1] || 'code'
  const highlighted = highlightCode(source, language)
  const copy = async () => {
    const text = codeRef.current?.innerText || ''
    try { await navigator.clipboard.writeText(text); setCopied(true); setTimeout(() => setCopied(false), 1300) } catch {}
  }
  return <div className="code-block"><div className="code-top"><span>{language}</span><button type="button" onClick={copy}>{copied ? 'Copied' : 'Copy code'}</button></div><pre ref={codeRef}><code>{highlighted}</code></pre></div>
}

function DiagramPreview({ diagram }) {
  const svgRef = useRef(null)
  const type = diagram.type || 'flowchart'
  const width = type === 'flowchart' ? 760 : 900
  const boxHeight = type === 'architecture' ? 90 : 76
  const positions = diagram.nodes.map((_, index) => {
    if (type === 'weighted-graph') {
      const angle = -Math.PI / 2 + (index / diagram.nodes.length) * Math.PI * 2
      return { x: 450 + Math.cos(angle) * 300, y: 295 + Math.sin(angle) * 215, r: 35 }
    }
    if (type === 'flowchart') return { x: 155, y: 35 + index * 112, w: 450, h: 68 }
    if (type === 'mind-map') return index === 0
      ? { x: 55, y: 275, w: 230, h: 76 }
      : { x: 470, y: 35 + (index - 1) * 112, w: 350, h: 76 }
    if (type === 'architecture') return { x: 45 + (index % 3) * 285, y: 60 + Math.floor(index / 3) * 165, w: 250, h: 90 }
    if (index === 0) return { x: 350, y: 235, w: 200, h: 76 }
    const angle = -Math.PI / 2 + ((index - 1) / Math.max(1, diagram.nodes.length - 1)) * Math.PI * 2
    return { x: 450 + Math.cos(angle) * 300 - 95, y: 275 + Math.sin(angle) * 210 - 38, w: 190, h: 76 }
  })
  const height = type === 'flowchart' ? 60 + diagram.nodes.length * 112 : type === 'mind-map' ? Math.max(300, 70 + (diagram.nodes.length - 1) * 112) : type === 'architecture' ? 165 + Math.ceil(diagram.nodes.length / 3) * 165 : 600
  const colors = getComputedStyle(document.documentElement)
  const palette = {
    page: colors.getPropertyValue('--page').trim(),
    surface: colors.getPropertyValue('--surface').trim(),
    text: colors.getPropertyValue('--text').trim(),
    muted: colors.getPropertyValue('--muted').trim(),
    line: colors.getPropertyValue('--line').trim(),
    accent: colors.getPropertyValue('--accent').trim(),
  }
  const fileBase = (diagram.title || 'ramu-diagram').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '') || 'ramu-diagram'
  const getSvgBlob = () => {
    const clone = svgRef.current.cloneNode(true)
    clone.setAttribute('xmlns', 'http://www.w3.org/2000/svg')
    clone.setAttribute('width', width)
    return new Blob([new XMLSerializer().serializeToString(clone)], { type: 'image/svg+xml;charset=utf-8' })
  }
  const downloadSvg = () => {
    const url = URL.createObjectURL(getSvgBlob())
    const link = document.createElement('a')
    link.href = url; link.download = `${fileBase}.svg`; link.click()
    URL.revokeObjectURL(url)
  }
  const downloadPng = () => {
    const url = URL.createObjectURL(getSvgBlob())
    const image = new Image()
    image.onload = () => {
      const canvas = document.createElement('canvas')
      canvas.width = width * 2; canvas.height = height * 2
      const context = canvas.getContext('2d')
      context.fillStyle = palette.page; context.fillRect(0, 0, canvas.width, canvas.height)
      context.drawImage(image, 0, 0, canvas.width, canvas.height)
      canvas.toBlob(blob => {
        if (blob) {
          const pngUrl = URL.createObjectURL(blob)
          const link = document.createElement('a')
          link.href = pngUrl; link.download = `${fileBase}.png`; link.click()
          URL.revokeObjectURL(pngUrl)
        }
        URL.revokeObjectURL(url)
      }, 'image/png')
    }
    image.onerror = () => URL.revokeObjectURL(url)
    image.src = url
  }
  const linesFor = label => {
    const words = label.split(/\s+/)
    const lines = []
    let line = ''
    for (const word of words) {
      if (line && `${line} ${word}`.length > (type === 'flowchart' ? 43 : 23)) { lines.push(line); line = word }
      else line = line ? `${line} ${word}` : word
    }
    if (line) lines.push(line)
    return lines.slice(0, 3)
  }
  const nodeIndex = new Map(diagram.nodes.map((node, index) => [node.id, index]))
  const centerOf = index => ({ x: positions[index].x + positions[index].w / 2, y: positions[index].y + positions[index].h / 2 })
  const typeLabel = { flowchart: 'Flowchart', 'concept-map': 'Concept map', 'mind-map': 'Mind map', architecture: 'System architecture', 'weighted-graph': 'Weighted graph' }[type]
  return <section className="diagram-result" aria-label="Generated diagram">
    <div className="diagram-result-header"><div><span className="eyebrow">RAMU’S {typeLabel.toUpperCase()}</span><h2>{diagram.title}</h2></div><div className="diagram-downloads"><button className="button secondary" onClick={downloadSvg}>Download SVG</button><button className="button primary" onClick={downloadPng}>Download PNG</button></div></div>
    <div className="diagram-canvas"><svg ref={svgRef} viewBox={`0 0 ${width} ${height}`} role="img" aria-label={`${diagram.title} ${typeLabel.toLowerCase()}`}>
      <defs><marker id="ramu-diagram-arrow" markerWidth="9" markerHeight="9" refX="7" refY="4.5" orient="auto"><path d="M0,0 L9,4.5 L0,9 z" fill={palette.accent} /></marker></defs>
      {diagram.edges.map((edge, index) => {
        const from = nodeIndex.get(edge.from); const to = nodeIndex.get(edge.to)
        if (from === undefined || to === undefined) return null
        const a = type === 'weighted-graph' ? positions[from] : centerOf(from); const b = type === 'weighted-graph' ? positions[to] : centerOf(to)
        if (type === 'weighted-graph') {
          const dx = b.x - a.x; const dy = b.y - a.y; const distance = Math.hypot(dx, dy) || 1
          const sx = a.x + dx / distance * a.r; const sy = a.y + dy / distance * a.r
          const tx = b.x - dx / distance * b.r; const ty = b.y - dy / distance * b.r
          const lx = (sx + tx) / 2 - dy / distance * 15; const ly = (sy + ty) / 2 + dx / distance * 15
          return <g key={`${edge.from}-${edge.to}-${index}`}><line x1={sx} y1={sy} x2={tx} y2={ty} stroke={palette.muted} strokeWidth="2" />{edge.label && <text x={lx} y={ly} textAnchor="middle" fill={palette.text} fontSize="16" paintOrder="stroke" stroke={palette.page} strokeWidth="5">{edge.label}</text>}</g>
        }
        const flow = type === 'flowchart'
        const sx = flow ? a.x : a.x + Math.sign(b.x - a.x) * positions[from].w / 2
        const sy = flow ? positions[from].y + positions[from].h : a.y
        const tx = flow ? b.x : b.x - Math.sign(b.x - a.x) * positions[to].w / 2
        const ty = flow ? positions[to].y : b.y
        const path = `M ${sx} ${sy} C ${sx + (tx - sx) * .35} ${sy + (ty - sy) * .15}, ${tx - (tx - sx) * .35} ${ty - (ty - sy) * .15}, ${tx} ${ty}`
        const arrow = ['flowchart', 'architecture'].includes(type)
        return <g key={`${edge.from}-${edge.to}-${index}`}><path d={path} fill="none" stroke={palette.accent} strokeWidth="2" markerEnd={arrow ? 'url(#ramu-diagram-arrow)' : undefined} />{edge.label && <text x={(sx + tx) / 2} y={(sy + ty) / 2 - 7} textAnchor="middle" fill={palette.muted} fontSize="12">{edge.label}</text>}</g>
      })}
      {diagram.nodes.map((node, index) => {
        const lines = linesFor(node.label)
        const p = positions[index]
        if (type === 'weighted-graph') return <g key={node.id}><circle cx={p.x} cy={p.y} r={p.r} fill={palette.surface} stroke={palette.muted} strokeWidth="2"/><text x={p.x} y={p.y + 5} textAnchor="middle" fill={palette.text} fontSize="17" fontWeight="600">{node.label}</text>{node.heuristic !== undefined && node.heuristic !== null && <text x={p.x} y={p.y - p.r - 11} textAnchor="middle" fill={palette.accent} fontSize="17" fontWeight="700">{`h=${node.heuristic}`}</text>}</g>
        const cx = p.x + p.w / 2; const cy = p.y + p.h / 2
        const firstY = cy - ((lines.length - 1) * 18) / 2 + 5
        const root = (type === 'concept-map' || type === 'mind-map') && index === 0
        return <g key={node.id}><rect x={p.x} y={p.y} width={p.w} height={p.h} rx={root ? 28 : 13} fill={root ? palette.accent : palette.surface} stroke={root ? palette.accent : palette.line} strokeWidth="1.5" /><text x={cx} y={firstY} textAnchor="middle" fill={root ? '#ffffff' : palette.text} fontSize="15" fontWeight="600">{lines.map((line, lineIndex) => <tspan key={lineIndex} x={cx} dy={lineIndex === 0 ? 0 : 18}>{line}</tspan>)}</text></g>
      })}
    </svg></div>
    <p className="diagram-caption">Generated from the topic using Ramu. Review the labels for accuracy before using the diagram in coursework.</p>
  </section>
}

function highlightCode(source, language) {
  const words = {
    java: 'abstract assert boolean break byte case catch char class const continue default do double else enum extends final finally float for if implements import instanceof int interface long new package private protected public return short static strictfp super switch synchronized this throw throws transient try void volatile while var record yield',
    python: 'and as assert async await break class continue def del elif else except False finally for from global if import in is lambda None nonlocal not or pass raise return True try while with yield self',
    c: 'auto break case char const continue default do double else enum extern float for goto if inline int long register restrict return short signed sizeof static struct switch typedef union unsigned void volatile while _Bool',
    'c++': 'alignas auto bool break case catch char class const constexpr continue default delete do double else enum explicit export extern false float for friend if inline int long namespace new noexcept nullptr operator private protected public return short signed sizeof static struct switch template this throw true try typedef typename union unsigned using virtual void volatile while',
    javascript: 'async await break case catch class const continue debugger default delete do else export extends false finally for from function if import in instanceof let new null of return static super switch this throw true try typeof undefined var void while yield',
  }
  const key = language.toLowerCase()
  const keyword = (words[key] || words[key === 'js' ? 'javascript' : key === 'py' ? 'python' : key === 'c++' ? 'c++' : 'java']).split(' ').join('|')
  const pattern = new RegExp(`(//[^\\n]*|/\\*[\\s\\S]*?\\*/|#[^\\n]*|"(?:\\\\.|[^"\\\\])*"|'(?:\\\\.|[^'\\\\])*'|\\x60(?:\\\\.|[^\\x60\\\\])*\\x60|\\b\\d+(?:\\.\\d+)?\\b|\\b(?:${keyword})\\b)`, 'g')
  const result = []
  let previous = 0
  let match
  while ((match = pattern.exec(source))) {
    if (match.index > previous) result.push(source.slice(previous, match.index))
    const token = match[0]
    const type = /^(\/\/|\/\*|#)/.test(token) ? 'syntax-comment' : /^("|'|`)/.test(token) ? 'syntax-string' : /^\d/.test(token) ? 'syntax-number' : 'syntax-keyword'
    result.push(<span className={type} key={`${match.index}-${token}`}>{token}</span>)
    previous = match.index + token.length
  }
  if (previous < source.length) result.push(source.slice(previous))
  return result
}

function MessageActions({ message, onBookmark, onSimplify, onRegenerate }) {
  const [copied, setCopied] = useState(false)
  const copy = async () => {
    try { await navigator.clipboard.writeText(message.content); setCopied(true); setTimeout(() => setCopied(false), 1300) } catch {}
  }
  return <div className="message-tools">
    <button onClick={copy} aria-label="Copy Ramu's answer">{copied ? 'Copied' : 'Copy'}</button>
    <button onClick={() => onBookmark(message)} aria-label="Save this answer">Save</button>
    <button onClick={() => onSimplify(message.content)}>Simplify</button>
    {onRegenerate && <button onClick={onRegenerate}>Regenerate</button>}
  </div>
}

function EmptyState({ icon = '✦', title, detail, action, onAction }) {
  return <div className="empty-state"><span className="empty-icon">{icon}</span><h3>{title}</h3><p>{detail}</p>{action && <button className="button secondary" onClick={onAction}>{action}</button>}</div>
}

function plainPreview(value) {
  return String(value || '').replace(/```[\s\S]*?```/g, 'Code example').replace(/\[([^\]]+)\]\([^)]+\)/g, '$1').replace(/[*_~`>#]/g, '').replace(/\s+/g, ' ').trim().slice(0, 110)
}

function Field({ label, children, hint }) {
  return <label className="field"><span>{label}</span>{children}{hint && <small>{hint}</small>}</label>
}

export default function App() {
  const [page, setPage] = useState('home')
  const [mobileNav, setMobileNav] = useState(false)
  const [theme, setTheme] = useState(() => localStorage.getItem(THEME_KEY) || 'light')
  const [difficulty, setDifficulty] = useState('BEGINNER')
  const [sessions, setSessions] = useState([])
  const [knowledgeDocs, setKnowledgeDocs] = useState([])
  const [knowledgeBusy, setKnowledgeBusy] = useState(false)
  const [knowledgeError, setKnowledgeError] = useState('')
  const [knowledgeNotice, setKnowledgeNotice] = useState('')
  const fileInput = useRef(null)
  const [activeSession, setActiveSession] = useState(() => localStorage.getItem(ACTIVE_SESSION) || localStorage.getItem('studywise-session') || '')
  const [messages, setMessages] = useState([])
  const [chatText, setChatText] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [search, setSearch] = useState('')
  const [bookmarks, setBookmarks] = useState([])
  const [flashcardSets, setFlashcardSets] = useState([])
  const [progress, setProgress] = useState({ attempted: 0, correct: 0, incorrect: 0, accuracy: null })
  const conversationEnd = useRef(null)

  // Shared educational-tool form state.
  const [subject, setSubject] = useState('')
  const [examTopic, setExamTopic] = useState('')
  const [examCount, setExamCount] = useState(5)
  const [topic, setTopic] = useState('')
  const [material, setMaterial] = useState('')
  const [answerFormat, setAnswerFormat] = useState('5-mark')
  const [toolResult, setToolResult] = useState('')
  const [toolBusy, setToolBusy] = useState(false)
  const [toolError, setToolError] = useState('')
  const [toolNotice, setToolNotice] = useState('')

  // Flashcards
  const [cards, setCards] = useState([])
  const [cardTopic, setCardTopic] = useState('')
  const [cardIndex, setCardIndex] = useState(0)
  const [revealed, setRevealed] = useState(false)
  const [selectedSet, setSelectedSet] = useState(null)

  // Topic practice
  const [practiceTopics, setPracticeTopics] = useState('')
  const [practiceSubject, setPracticeSubject] = useState('')
  const [quiz, setQuiz] = useState(null)
  const [quizIndex, setQuizIndex] = useState(0)
  const [quizChoice, setQuizChoice] = useState('')
  const [quizResult, setQuizResult] = useState(null)
  const [quizBusy, setQuizBusy] = useState(false)

  // Code explainer
  const [code, setCode] = useState('')
  const [language, setLanguage] = useState('Java')
  const [codeAction, setCodeAction] = useState('explain')
  const [codeResult, setCodeResult] = useState('')

  // Simplification and comparison
  const [sourceAnswer, setSourceAnswer] = useState('')
  const [simplifyLevel, setSimplifyLevel] = useState('beginner')
  const [topicA, setTopicA] = useState('')
  const [topicB, setTopicB] = useState('')
  const [studyMode, setStudyMode] = useState('notes')
  const [studyText, setStudyText] = useState('')
  const [studyCount, setStudyCount] = useState(5)
  const [diagramResult, setDiagramResult] = useState(null)
  const [diagramType, setDiagramType] = useState('flowchart')
  const [videoTopic, setVideoTopic] = useState('')
  const [videoLanguage, setVideoLanguage] = useState('en')
  const [videoSearchUrl, setVideoSearchUrl] = useState('')
  const [videoResults, setVideoResults] = useState([])
  const [videoBusy, setVideoBusy] = useState(false)
  const [videoError, setVideoError] = useState('')

  const activePage = NAV.find(item => item.id === page) || NAV[0]
  const titleForSession = sessions.find(item => item.id === activeSession)?.title || 'Untitled conversation'
  const currentQuestion = quiz?.questions?.[quizIndex]
  const quizComplete = Boolean(quiz?.questions?.length && quiz.questions.every(question => question.answered))
  const answeredCount = quiz?.questions?.filter(question => question.answered).length || 0
  const correctCount = quiz?.questions?.filter(question => question.is_correct).length || 0

  const loadSessions = useCallback(async (query = '') => {
    const data = await api(`/api/sessions?search=${encodeURIComponent(query)}`)
    setSessions(data.sessions || [])
  }, [])
  const loadSaved = useCallback(async (query = '') => {
    const [saved, sets] = await Promise.all([
      api(`/api/bookmarks?search=${encodeURIComponent(query)}`),
      api(`/api/flashcards?search=${encodeURIComponent(query)}`),
    ])
    setBookmarks(saved.items || [])
    setFlashcardSets(sets.sets || [])
  }, [])
  const loadProgress = useCallback(async () => setProgress(await api('/api/progress')), [])
  const loadKnowledge = useCallback(async () => {
    const data = await api('/api/knowledge')
    setKnowledgeDocs(data.documents || [])
  }, [])

  async function searchVideos(event) {
    event.preventDefault()
    if (!videoTopic.trim() || videoBusy) return
    setVideoBusy(true)
    setVideoError('')
    setVideoResults([])
    setVideoSearchUrl('')
    try {
      const data = await api('/api/videos/search', {
        method: 'POST',
        body: { topic: videoTopic.trim(), language: videoLanguage },
      })
      setVideoResults(data.videos || [])
      if (!data.videos?.length) setVideoError('No videos found for that topic. Try a different search term.')
    } catch (problem) {
      setVideoError(problem.message)
    } finally {
      setVideoBusy(false)
    }
  }

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    localStorage.setItem(THEME_KEY, theme)
  }, [theme])

  useEffect(() => {
    Promise.all([loadSessions(), loadSaved(), loadProgress(), loadKnowledge()]).catch(error => setError(error.message))
    const stored = localStorage.getItem(ACTIVE_SESSION) || localStorage.getItem('studywise-session')
    if (stored) {
      localStorage.setItem(ACTIVE_SESSION, stored)
      localStorage.removeItem('studywise-session')
      api(`/api/history/${stored}`).then(data => setMessages(data.messages || [])).catch(() => {
        localStorage.removeItem(ACTIVE_SESSION)
        localStorage.removeItem('studywise-session')
        setActiveSession('')
      })
    }
  }, [loadSessions, loadSaved, loadProgress, loadKnowledge])

  useEffect(() => { conversationEnd.current?.scrollIntoView({ behavior: 'smooth', block: 'end' }) }, [messages, busy])

  async function selectSession(id) {
    setError('')
    try {
      const data = await api(`/api/history/${id}`)
      setActiveSession(id)
      localStorage.setItem(ACTIVE_SESSION, id)
      setMessages(data.messages || [])
      setPage('chat')
      setMobileNav(false)
    } catch (problem) { setError(problem.message) }
  }

  async function newChat() {
    setActiveSession('')
    localStorage.removeItem(ACTIVE_SESSION)
    localStorage.removeItem('studywise-session')
    setMessages([])
    setChatText('')
    setError('')
    setNotice('')
    setPage('chat')
    setMobileNav(false)
    try {
      const created = await api('/api/sessions', { method: 'POST' })
      setActiveSession(created.session_id)
      localStorage.setItem(ACTIVE_SESSION, created.session_id)
      await loadSessions()
    } catch (problem) { setError(problem.message) }
  }

  async function sendChat(value = chatText) {
    const prompt = value.trim()
    if (!prompt || busy) return
    setBusy(true); setError(''); setNotice(''); setChatText('')
    const optimistic = [...messages, { role: 'user', content: prompt, created_at: new Date().toISOString(), pending: true }]
    setMessages(optimistic)
    try {
      const data = await api('/api/chat', { method: 'POST', body: { session_id: activeSession || undefined, message: prompt, difficulty } })
      const sid = data.session_id
      setActiveSession(sid)
      localStorage.setItem(ACTIVE_SESSION, sid)
      setMessages(prev => [...prev.filter(item => !item.pending), { role: 'assistant', content: typeof data.reply === 'string' ? data.reply : JSON.stringify(data.reply), message_id: data.message_id, created_at: new Date().toISOString() }])
      await loadSessions()
    } catch (problem) {
      setMessages(current => current.filter(item => !item.pending))
      setChatText(prompt)
      setError(problem.message)
    } finally { setBusy(false) }
  }

  async function openChat(id) {
    await selectSession(id)
  }

  async function renameChat(session) {
    const proposed = window.prompt('Rename this conversation', session.title || '')
    if (!proposed?.trim()) return
    try {
      await api(`/api/sessions/${session.id}`, { method: 'PATCH', body: { title: proposed.trim() } })
      await loadSessions(search)
      setNotice('Conversation renamed.')
    } catch (problem) { setError(problem.message) }
  }

  async function deleteChat(session) {
    if (!window.confirm(`Delete “${session.title || 'this chat'}” and its messages? This cannot be undone.`)) return
    try {
      await api(`/api/sessions/${session.id}`, { method: 'DELETE' })
      if (activeSession === session.id) await newChat()
      else await loadSessions(search)
      setNotice('Conversation deleted.')
    } catch (problem) { setError(problem.message) }
  }

  async function bookmarkAnswer(message) {
    try {
      await api('/api/bookmarks', { method: 'POST', body: { title: message.content.split('\n')[0].replace(/^#+\s*/, '').slice(0, 120) || 'Ramu answer', content: message.content, source: 'chat' } })
      await loadSaved()
      setNotice('Answer saved to your items.')
    } catch (problem) { setError(problem.message) }
  }

  async function simplify(text) {
    setSourceAnswer(text); setSimplifyLevel('beginner'); setToolResult(''); setToolError(''); setPage('simplify')
  }

  async function runTool(tool) {
    setToolError(''); setToolNotice(''); setToolResult(''); setToolBusy(true)
    if (tool === 'code') setCodeResult('')
    if (tool === 'diagram') setDiagramResult(null)
    try {
      const body = { tool, difficulty }
      if (tool === 'exam') Object.assign(body, { subject, topic: examTopic, count: examCount, material, answer_format: answerFormat })
      if (tool === 'step') Object.assign(body, { topic })
    if (tool === 'diagram') Object.assign(body, { subject, topic, diagram_type: diagramType })
      if (tool === 'flashcards') Object.assign(body, { topic: cardTopic || topic, count: 8 })
      if (tool === 'code') Object.assign(body, { code, language, code_action: codeAction })
      if (tool === 'simplify') Object.assign(body, { source_answer: sourceAnswer, simplify_level: simplifyLevel })
      if (tool === 'compare') Object.assign(body, { topic_a: topicA, topic_b: topicB })
      const data = await api('/api/study/tools', { method: 'POST', body })
      if (tool === 'diagram' && data.diagram) {
        setDiagramResult(data.diagram)
      } else if (tool === 'flashcards' && data.cards) {
        setCards(data.cards); setCardTopic(cardTopic || topic); setCardIndex(0); setRevealed(false); setSelectedSet(null)
        setToolNotice('Flashcards are ready. Save this set to revisit it later.')
      } else if (tool === 'code') setCodeResult(data.reply || '')
      else setToolResult(data.reply || '')
    } catch (problem) { setToolError(problem.message) }
    finally { setToolBusy(false) }
  }

  async function saveCards() {
    if (!cards.length) return
    try {
      const saved = await api('/api/flashcards', { method: 'POST', body: { title: cardTopic || 'Study flashcards', topic: cardTopic || 'Study topic', cards } })
      await loadSaved()
      setSelectedSet(saved)
      setToolNotice('Flashcard set saved.')
    } catch (problem) { setToolError(problem.message) }
  }

  async function loadFlashcards(setId) {
    try {
      const data = await api(`/api/flashcards/${setId}`)
      setSelectedSet(data); setCards(data.cards || []); setCardTopic(data.topic); setCardIndex(0); setRevealed(false); setPage('flashcards')
    } catch (problem) { setToolError(problem.message) }
  }

  function moveCard(direction) {
    if (!cards.length) return
    setCardIndex(index => (index + direction + cards.length) % cards.length)
    setRevealed(false)
  }

  function shuffleCards() {
    setCards(previous => {
      const next = [...previous]
      for (let index = next.length - 1; index > 0; index--) {
        const swap = Math.floor(Math.random() * (index + 1))
        ;[next[index], next[swap]] = [next[swap], next[index]]
      }
      return next
    })
    setCardIndex(0); setRevealed(false)
  }

  async function startPractice() {
    const topics = practiceTopics.split(/[\n,;]/).map(value => value.trim()).filter(Boolean)
    if (!topics.length) { setToolError('Add at least one topic first.'); return }
    setQuizBusy(true); setToolError(''); setQuiz(null); setQuizResult(null)
    try {
      const data = await api('/api/study/practice', { method: 'POST', body: { subject: practiceSubject, topics, count: 5, difficulty } })
      if (data.reply) { setToolError(data.reply); return }
      setQuiz(data); setQuizIndex(0); setQuizChoice(''); setQuizResult(null)
    } catch (problem) { setToolError(problem.message) }
    finally { setQuizBusy(false) }
  }

  async function submitPracticeAnswer() {
    if (!quiz || !currentQuestion || !quizChoice || currentQuestion.answered) return
    setQuizBusy(true); setToolError('')
    try {
      const data = await api(`/api/study/practice/${quiz.quiz_id}/questions/${currentQuestion.question_id}/answer`, { method: 'POST', body: { choice: quizChoice } })
      const refreshed = await api(`/api/study/practice/${quiz.quiz_id}`)
      setQuiz(refreshed)
      setQuizResult(data)
      await loadProgress()
    } catch (problem) { setToolError(problem.message) }
    finally { setQuizBusy(false) }
  }

  function goQuestion(index) {
    setQuizIndex(index); setQuizChoice(quiz?.questions?.[index]?.choice || ''); setQuizResult(null)
  }

  async function removeBookmark(item) {
    if (!window.confirm(`Remove “${item.title}” from saved items?`)) return
    try { await api(`/api/bookmarks/${item.bookmark_id}`, { method: 'DELETE' }); await loadSaved(search); setNotice('Saved item removed.') }
    catch (problem) { setError(problem.message) }
  }

  async function removeFlashcardSet(item) {
    if (!window.confirm(`Delete the flashcard set “${item.title}”?`)) return
    try { await api(`/api/flashcards/${item.set_id}`, { method: 'DELETE' }); await loadSaved(search); setNotice('Flashcard set deleted.') }
    catch (problem) { setError(problem.message) }
  }

  async function saveToolResult(source = page) {
    if (!toolResult.trim()) return
    const label = source === 'compare' ? `${topicA} vs ${topicB}` : source === 'simplify' ? 'Simplified answer' : source === 'exam' ? examTopic : topic || source
    try {
      await api('/api/bookmarks', { method: 'POST', body: { title: label.slice(0, 120), content: toolResult, source } })
      await loadSaved(); setToolNotice('Answer saved to your items.')
    } catch (problem) { setToolError(problem.message) }
  }

  async function runExistingStudyTool() {
    setToolError(''); setToolNotice(''); setToolResult(''); setToolBusy(true)
    try {
      const body = { difficulty, session_id: activeSession || undefined }
      if (studyMode === 'summarize') body.text = studyText
      else Object.assign(body, { topic: topic || studyText, count: studyCount })
      const data = await api(`/api/study/${studyMode}`, { method: 'POST', body })
      setToolResult(Array.isArray(data.reply) ? JSON.stringify(data.reply, null, 2) : data.reply || '')
      if (data.session_id) {
        setActiveSession(data.session_id)
        localStorage.setItem(ACTIVE_SESSION, data.session_id)
        await loadSessions()
      }
    } catch (problem) { setToolError(problem.message) }
    finally { setToolBusy(false) }
  }

  async function feedback(messageId, rating) {
    try { await api('/api/feedback', { method: 'POST', body: { message_id: messageId, rating } }); setNotice('Thanks for the feedback.') }
    catch (problem) { setError(problem.message) }
  }

  async function uploadKnowledge(event) {
    const files = [...(event.target.files || [])]
    event.target.value = ''
    if (!files.length) return
    setKnowledgeBusy(true)
    setKnowledgeError('')
    setKnowledgeNotice('')
    const uploaded = []
    try {
      for (const file of files) {
        const extensionType = { pdf: 'application/pdf', png: 'image/png', jpg: 'image/jpeg', jpeg: 'image/jpeg', webp: 'image/webp', txt: 'text/plain', md: 'text/markdown', csv: 'text/csv', docx: 'application/vnd.openxmlformats-officedocument.wordprocessingml.document', pptx: 'application/vnd.openxmlformats-officedocument.presentationml.presentation', odt: 'application/vnd.oasis.opendocument.text', html: 'text/html', htm: 'text/html', json: 'application/json', xml: 'application/xml', rtf: 'application/rtf', yaml: 'application/yaml', yml: 'application/yaml', log: 'text/plain', tex: 'application/x-tex', sql: 'application/sql', py: 'text/x-python', java: 'text/x-java-source', js: 'text/javascript', ts: 'text/typescript', c: 'text/x-c', h: 'text/x-c', cpp: 'text/x-c++src', css: 'text/css', sh: 'text/x-shellscript', ini: 'text/plain' }[file.name.split('.').pop().toLowerCase()]
        const contentType = extensionType || file.type || 'application/octet-stream'
        const response = await fetch(`${API}/api/knowledge?filename=${encodeURIComponent(file.name)}`, {
          method: 'POST', headers: { 'Content-Type': contentType }, body: file,
        })
        const data = await response.json().catch(() => ({}))
        if (!response.ok) throw new Error(data.detail || `Could not add ${file.name}.`)
        uploaded.push(file.name)
      }
      if (uploaded.length) setKnowledgeNotice(`${uploaded.length} ${uploaded.length === 1 ? 'file' : 'files'} added to the shared study library. Ramu can use them to answer related questions.`)
    } catch (problem) {
      if (uploaded.length) setKnowledgeNotice(`${uploaded.length} ${uploaded.length === 1 ? 'file' : 'files'} added before the next file failed.`)
      setKnowledgeError(problem.message)
    } finally {
      await loadKnowledge().catch(() => {})
      setKnowledgeBusy(false)
    }
  }

  async function deleteKnowledge(document) {
    if (!window.confirm(`Remove “${document.filename}” from shared study files?`)) return
    try {
      await api(`/api/knowledge/${document.document_id}`, { method: 'DELETE' })
      await loadKnowledge()
    } catch (problem) { setKnowledgeError(problem.message) }
  }

  function go(pageId) {
    setPage(pageId); setError(''); setNotice(''); setToolError(''); setToolNotice(''); setMobileNav(false)
    if (pageId !== 'flashcards') setSelectedSet(null)
  }

  const recentSessions = sessions.slice(0, 8)
  const recentSaved = [
    ...bookmarks.map(item => ({ ...item, kind: 'answer', key: `bookmark-${item.bookmark_id}` })),
    ...flashcardSets.map(item => ({ ...item, kind: 'flashcards', key: `flashcard-${item.set_id}` })),
  ].sort((a, b) => String(b.created_at).localeCompare(String(a.created_at))).slice(0, 3)
  const pageTitle = page === 'chat' && activeSession ? titleForSession : activePage.label
  const topicPlaceholder = 'e.g. Dijkstra’s shortest-path algorithm'
  const matchedSessions = useMemo(() => sessions, [sessions])

  return <div className="app-shell">
    {mobileNav && <button className="mobile-backdrop" aria-label="Close navigation" onClick={() => setMobileNav(false)} />}
    <aside className={`sidebar${mobileNav ? ' open' : ''}`} aria-label="Main navigation">
      <div className="sidebar-brand-row"><button className="brand" onClick={() => go('home')} aria-label="Ramu home"><span className="brand-mark">R</span><span className="brand-copy"><strong>ramu</strong><small>YOUR STUDY PARTNER</small></span></button><button className="theme-toggle sidebar-theme-toggle" onClick={() => setTheme(value => value === 'light' ? 'dark' : 'light')} aria-label={`Switch to ${theme === 'light' ? 'dark' : 'light'} theme`} title="Change theme">{theme === 'light' ? '☾' : '☀'}</button></div>
      <button className="new-chat" onClick={newChat}><span>＋</span> New chat</button>
      <section className="sidebar-history" aria-label="Chat history">
        <div className="sidebar-history-heading"><span>CHAT HISTORY</span><button onClick={() => go('history')} aria-label="View all conversations">•••</button></div>
        <label className="sidebar-history-search"><span aria-hidden="true">⌕</span><input value={search} onChange={event => { setSearch(event.target.value); loadSessions(event.target.value).catch(problem => setError(problem.message)) }} placeholder="Search chats" aria-label="Search chat history" /></label>
        <div className="sidebar-history-list">
          {recentSessions.length ? recentSessions.map(item => <button key={item.id} className={`sidebar-history-item${activeSession === item.id ? ' selected' : ''}`} onClick={() => openChat(item.id)} title={item.title}>
            <span className="sidebar-history-icon">◌</span><span className="sidebar-history-copy"><strong>{item.title || 'New chat'}</strong><small>{plainPreview(item.preview) || 'No messages yet'}</small></span>
          </button>) : <p className="sidebar-history-empty">Your conversations will appear here.</p>}
        </div>
        <button className="sidebar-history-all" onClick={() => go('history')}>View all conversations <span>→</span></button>
      </section>
      <div className="sidebar-difficulty"><label htmlFor="difficulty-level">Learning level</label><select id="difficulty-level" value={difficulty} onChange={event => setDifficulty(event.target.value)}><option value="BEGINNER">Beginner</option><option value="INTERMEDIATE">Intermediate</option><option value="ADVANCED">Advanced</option></select></div>
    </aside>

    <main className="main-panel">
      <nav className="feature-nav" aria-label="Study features">
        <button className="mobile-menu" onClick={() => setMobileNav(true)} aria-label="Open navigation">☰</button>
        {NAV.map(item => <button key={item.id} className={`feature-link${page === item.id ? ' active' : ''}`} onClick={() => go(item.id)} aria-current={page === item.id ? 'page' : undefined}>
          <Icon>{item.icon}</Icon><span>{item.label}</span>{item.id === 'saved' && bookmarks.length > 0 && <small className="nav-count">{bookmarks.length}</small>}
        </button>)}
      </nav>
      <input ref={fileInput} type="file" accept="*/*" multiple hidden onChange={uploadKnowledge} />

      {error && <div className="global-alert" role="alert"><span>{error}</span><button onClick={() => setError('')} aria-label="Dismiss">×</button></div>}
      {notice && <div className="global-notice" role="status"><span>{notice}</span><button onClick={() => setNotice('')} aria-label="Dismiss">×</button></div>}

      <div className={`page-content page-${page}`}>
        {page === 'home' && <section className="dashboard">
          <div className="welcome-card"><div className="welcome-copy"><div className="eyebrow"><span className="status-pip" /> YOUR STUDY SPACE</div><h1>Hey, I’m Ramu.<br /><em>What are we learning today?</em></h1><p>Ask a question or choose a study tool. We’ll take it one clear step at a time.</p><button className="button primary" onClick={() => go('chat')}>Start a conversation <span>↗</span></button></div><div className="ramu-illustration" aria-hidden="true"><div className="ramu-sun">✳</div><span>R</span><i /><b /></div></div>
          <div className="section-heading"><div><span className="eyebrow">PICK UP WHERE YOU LEFT OFF</span><h2>What would help right now?</h2></div></div>
          <div className="quick-grid">
            {[
      ['exam', '▤', 'Prepare questions', 'Generate a chosen number of questions with answers.', 'Exam preparation'],
      ['diagram', '⌘', 'Make a diagram', 'Choose a visual format, including weighted graphs for search problems.', 'Diagram maker'],
              ['study', '≋', 'Make notes or practise viva', 'Review notes, MCQs, and oral questions.', 'Notes & viva'],
              ['step', '↗', 'Learn step by step', 'Break a tricky concept into smaller ideas.', 'Step-by-step learning'],
              ['flashcards', '▣', 'Make flashcards', 'Turn a topic or notes into quick review cards.', 'Flashcards'],
              ['practice', '✓', 'Test your knowledge', 'Try a topic-based quiz and track your score.', 'Practice quiz'],
              ['code', '</>', 'Understand code', 'Read through a program with Ramu.', 'Code explainer'],
              ['chat', '◌', 'Ask a doubt', 'Get a direct explanation and follow-up help.', 'AI Chat'],
            ].map(([id, icon, heading, detail, button]) => <button key={id} className="quick-card" onClick={() => go(id)}><span className="quick-icon">{icon}</span><span className="quick-card-copy"><strong>{heading}</strong><small>{detail}</small><em>{button} <b>→</b></em></span></button>)}
          </div>
          <div className="dashboard-bottom">
            <section className="dashboard-list"><div className="list-heading"><div><span className="eyebrow">RECENT</span><h3>Conversations</h3></div><button className="text-button" onClick={() => go('history')}>View history →</button></div>
            {recentSessions.length ? recentSessions.slice(0, 3).map(item => <button className="list-row" key={item.id} onClick={() => openChat(item.id)}><span className="list-row-icon">◌</span><span><strong>{item.title}</strong><small>{plainPreview(item.preview) || 'Open this conversation'}</small></span><b>→</b></button>) : <p className="subtle-empty">Your recent chats will show here after you start a conversation.</p>}
            </section>
            <section className="progress-card"><span className="eyebrow">PRACTICE ACTIVITY</span><h3>Your progress</h3>{progress.attempted ? <><div className="progress-numbers"><strong>{progress.accuracy}%</strong><span>accuracy</span></div><div className="progress-track"><i style={{ width: `${progress.accuracy}%` }} /></div><p>{progress.correct} correct · {progress.incorrect} to revisit · {progress.attempted} attempted</p></> : <div className="progress-empty"><span>◷</span><p>Your quiz progress will appear after you answer practice questions.</p><button className="text-button" onClick={() => go('practice')}>Try a quiz →</button></div>}</section>
          </div>
          <section className="dashboard-list"><div className="list-heading"><div><span className="eyebrow">YOUR LIBRARY</span><h3>Recently saved</h3></div><button className="text-button" onClick={() => go('saved')}>Open library →</button></div>{recentSaved.length ? recentSaved.map(item => <button className="list-row" key={item.key} onClick={() => item.kind === 'flashcards' ? loadFlashcards(item.set_id) : go('saved')}><span className="list-row-icon">{item.kind === 'answer' ? '☆' : '▣'}</span><span><strong>{item.title}</strong><small>{item.kind === 'flashcards' ? `${item.card_count} cards · ${item.topic}` : plainPreview(item.content)}</small></span><b>→</b></button>) : <p className="subtle-empty">Your saved answers and flashcards will appear here.</p>}</section>
        </section>}

        {page === 'chat' && <section className="chat-page">
          <div className="chat-title-row"><div><span className="eyebrow">YOUR AI STUDY PARTNER</span><h1>{activeSession ? pageTitle : 'Let’s work it out.'}</h1></div>{activeSession && <button className="button secondary small" onClick={() => newChat()}>＋ New chat</button>}</div>
          {messages.length === 0 ? <div className="chat-empty"><div className="assistant-orb">R</div><h2>What would you like to understand?</h2><p>Ask about your syllabus, a computer science concept, or a problem you’re working through.</p><div className="prompt-suggestions">{['Explain Java in simple terms', 'Compare TCP and UDP', 'Help me understand recursion'].map(suggestion => <button key={suggestion} onClick={() => sendChat(suggestion)}>{suggestion}<span>↗</span></button>)}</div></div>
            : <div className="conversation" aria-live="polite">{messages.map((message, index) => <article key={`${message.message_id || index}-${index}`} className={`message ${message.role}`}>
              <div className={`avatar ${message.role === 'assistant' ? 'ramu-avatar' : 'user-avatar'}`}>{message.role === 'assistant' ? 'R' : 'Y'}</div>
              <div className="message-body"><div className="message-meta"><strong>{message.role === 'assistant' ? 'Ramu' : 'You'}</strong><time>{message.created_at ? new Date(message.created_at).toLocaleTimeString([], { hour: 'numeric', minute: '2-digit' }) : 'Just now'}</time></div>
                <div className="message-content">{message.role === 'assistant' ? <AssistantContent text={message.content} /> : <p>{message.content}</p>}</div>
                {message.role === 'assistant' && <MessageActions message={message} onBookmark={bookmarkAnswer} onSimplify={simplify} onRegenerate={index === messages.length - 1 ? () => sendChat([...messages].reverse().find(item => item.role === 'user')?.content || '') : undefined} />}
                {message.role === 'assistant' && message.message_id && <div className="feedback"><span>Was this helpful?</span><button onClick={() => feedback(message.message_id, 1)} aria-label="Helpful">👍</button><button onClick={() => feedback(message.message_id, -1)} aria-label="Not helpful">👎</button></div>}
              </div></article>)}{busy && <div className="thinking"><span className="assistant-orb small-orb">R</span><span className="thinking-dots"><i /><i /><i /></span><span>Ramu is thinking…</span></div>}<div ref={conversationEnd} /></div>}
          <form className="chat-composer" onSubmit={event => { event.preventDefault(); sendChat() }}><textarea value={chatText} onChange={event => setChatText(event.target.value)} onKeyDown={event => { if (event.key === 'Enter' && !event.shiftKey) { event.preventDefault(); sendChat() } }} placeholder="Ask Ramu a question…" aria-label="Ask Ramu a question" rows="2" maxLength="4000" />{(knowledgeNotice || knowledgeError) && <div className={`composer-upload-message${knowledgeError ? ' error' : ''}`} role={knowledgeError ? 'alert' : 'status'}>{knowledgeError || knowledgeNotice}</div>}<div className="composer-footer"><div className="composer-footer-start"><button type="button" className="composer-attach" aria-label="Add a document to the shared library" title="Add a document to the shared study library" disabled={knowledgeBusy} onClick={() => fileInput.current?.click()}><span aria-hidden="true">📎</span>{knowledgeBusy ? 'Adding…' : 'Add files'}</button><span className="composer-shortcut">Enter to send · Shift + Enter for a new line</span></div><button className="button primary send-button" disabled={busy || !chatText.trim()}>{busy ? 'Thinking…' : 'Send'} <span>↑</span></button></div></form>
        </section>}

        {(page === 'exam' || page === 'step') && <section className="tool-page">
          <div className="page-intro"><span className="eyebrow">STUDY TOOL</span><h1>{page === 'exam' ? 'Practise questions on a topic.' : 'Make a difficult concept click.'}</h1><p>{page === 'exam' ? 'Choose how many questions you want. Ramu will create each question with its answer.' : 'Ramu will build a clear explanation from the basic idea to a quick review.'}</p></div>
          <div className="tool-card"><div className="form-grid">{page === 'exam' ? <><Field label="Subject (optional)"><input value={subject} onChange={event => setSubject(event.target.value)} placeholder="e.g. Computer Networks" /></Field><Field label="Topic"><input value={examTopic} onChange={event => setExamTopic(event.target.value)} placeholder="e.g. TCP congestion control" /></Field><Field label="Number of questions"><select value={examCount} onChange={event => setExamCount(Number(event.target.value))}>{[1, 3, 5, 10, 15, 20].map(value => <option key={value} value={value}>{value} {value === 1 ? 'question' : 'questions'}</option>)}</select></Field><Field label="Answer format"><select value={answerFormat} onChange={event => setAnswerFormat(event.target.value)}><option value="2-mark">2-mark answer</option><option value="5-mark">5-mark answer</option><option value="10-mark">10-mark answer</option><option value="long-form">Long-form answer</option><option value="quick-revision">Quick revision answer</option></select></Field></> : <><Field label="Subject"><input value={subject} onChange={event => setSubject(event.target.value)} placeholder="e.g. Computer Networks" /></Field><Field label="Topic"><input value={topic} onChange={event => setTopic(event.target.value)} placeholder={topicPlaceholder} /></Field></>}</div>
            {page === 'exam' && <Field label="Optional syllabus or study material"><textarea value={material} onChange={event => setMaterial(event.target.value)} placeholder="Paste relevant notes or syllabus text…" rows="5" /></Field>}
            <button className="button primary" disabled={toolBusy || !(page === 'exam' ? examTopic.trim() : topic.trim())} onClick={() => runTool(page)}>{toolBusy ? 'Ramu is preparing…' : page === 'exam' ? 'Generate questions and answers' : 'Explain this concept'} <span>↗</span></button>
          </div>{toolError && <div className="inline-alert" role="alert">{toolError}</div>}{toolNotice && <div className="inline-notice" role="status">{toolNotice}</div>}{toolResult && <ResultCard text={toolResult} onSave={() => saveToolResult(page)} />}
        </section>}

        {page === 'diagram' && <section className="tool-page"><div className="page-intro"><span className="eyebrow">VISUAL LEARNING</span><h1>Turn a topic into a diagram.</h1><p>Choose the visual format that best fits your topic, then view and download the result.</p></div><div className="tool-card compact-form"><Field label="Subject (optional)"><input value={subject} onChange={event => setSubject(event.target.value)} placeholder="e.g. Artificial Intelligence" /></Field><Field label="Topic"><input value={topic} onChange={event => setTopic(event.target.value)} placeholder="e.g. A* search algorithm" /></Field><Field label="Diagram type"><select value={diagramType} onChange={event => { setDiagramType(event.target.value); setDiagramResult(null) }}><option value="flowchart">Flowchart — steps or decisions</option><option value="concept-map">Concept map — related ideas</option><option value="mind-map">Mind map — central topic and branches</option><option value="architecture">System architecture — components and connections</option><option value="weighted-graph">Weighted graph — nodes, edge costs, and heuristics</option></select></Field><button className="button primary" disabled={toolBusy || !topic.trim()} onClick={() => runTool('diagram')}>{toolBusy ? 'Drawing your diagram…' : 'Create diagram'} <span>↗</span></button></div>{toolError && <div className="inline-alert" role="alert">{toolError}</div>}{diagramResult && <DiagramPreview diagram={diagramResult} />}</section>}

        {page === 'videos' && <section className="tool-page video-page">
          <div className="page-intro"><span className="eyebrow">WATCH AND LEARN</span><h1>Find a lesson in your language.</h1><p>Ramu searches YouTube and ranks results by likes so you get the most helpful videos first.</p></div>
          <form className="tool-card video-search-form" onSubmit={searchVideos}>
            <Field label="Topic"><input value={videoTopic} onChange={event => { setVideoTopic(event.target.value); setVideoResults([]); setVideoError('') }} placeholder="e.g. A* search algorithm" required minLength="2" maxLength="200" /></Field>
            <Field label="Video language"><select value={videoLanguage} onChange={event => { setVideoLanguage(event.target.value); setVideoResults([]); setVideoError('') }}>{VIDEO_LANGUAGES.map(([code, label]) => <option key={code} value={code}>{label}</option>)}</select></Field>
            <button className="button primary" type="submit" disabled={videoBusy || videoTopic.trim().length < 2}>{videoBusy ? 'Searching…' : 'Find videos'} <span>▶</span></button>
          </form>
          {videoError && <div className="inline-alert" role="alert">{videoError}</div>}
          {videoResults.length > 0 && <div className="video-results-grid">
            <div className="list-heading"><div><span className="eyebrow">TOP RESULTS</span><h2>{videoTopic.trim()}</h2></div><p className="muted-label">Sorted by {videoResults[0]?.like_count != null ? 'likes' : 'views'} · {videoResults.length} videos</p></div>
            {videoResults.map((video, index) => <a key={video.video_id} className="video-card" href={video.url} target="_blank" rel="noreferrer noopener">
              {video.thumbnail && <div className="video-thumb"><img src={video.thumbnail} alt="" loading="lazy" /><span className="video-play-badge">▶</span></div>}
              <div className="video-info">
                <span className="video-rank">#{index + 1}</span>
                <strong className="video-title">{video.title}</strong>
                <small className="video-channel">{video.channel}</small>
                <div className="video-meta">
                  {video.view_count != null && <span>{Number(video.view_count).toLocaleString()} views</span>}
                  {video.like_count != null && <span>👍 {Number(video.like_count).toLocaleString()}</span>}
                  {video.duration != null && <span>⏱ {Math.floor(video.duration / 60)}:{String(video.duration % 60).padStart(2, '0')}</span>}
                </div>
              </div>
            </a>)}
          </div>}
        </section>}

        {page === 'flashcards' && <section className="tool-page">
          <div className="page-intro"><span className="eyebrow">ACTIVE RECALL</span><h1>Remember more, one card at a time.</h1><p>Generate a set, flip through the cards, and save it to come back later.</p></div>
          <div className="tool-card compact-form"><Field label="Topic or notes"><textarea value={cardTopic} onChange={event => setCardTopic(event.target.value)} placeholder="e.g. OSI layers, SQL joins, or paste your notes…" rows="3" /></Field><button className="button primary" disabled={toolBusy || !cardTopic.trim()} onClick={() => runTool('flashcards')}>{toolBusy ? 'Making cards…' : 'Generate flashcards'} <span>✦</span></button></div>
          {toolError && <div className="inline-alert" role="alert">{toolError}</div>}{toolNotice && <div className="inline-notice" role="status">{toolNotice}</div>}
          {cards.length > 0 && <div className="flashcard-area"><div className="flashcard-toolbar"><span>{selectedSet ? selectedSet.title : cardTopic}</span><span>Card {cardIndex + 1} of {cards.length}</span></div><button className={`flashcard${revealed ? ' is-revealed' : ''}`} onClick={() => setRevealed(value => !value)} aria-label={revealed ? 'Show question' : 'Reveal answer'}><span className="flashcard-label">{revealed ? 'ANSWER' : 'QUESTION'}</span><strong>{revealed ? cards[cardIndex]?.answer : cards[cardIndex]?.question}</strong><small>{revealed ? 'Click to return to the question' : 'Tap to reveal the answer'}</small></button><div className="flashcard-progress"><i style={{ width: `${((cardIndex + 1) / cards.length) * 100}%` }} /></div><div className="flashcard-actions"><button className="button secondary" onClick={() => moveCard(-1)}>← Previous</button><button className="button ghost" onClick={shuffleCards}>Shuffle</button>{!selectedSet && <button className="button secondary" onClick={saveCards}>Save set</button>}<button className="button primary" onClick={() => moveCard(1)}>Next card →</button></div></div>}
          <div className="saved-subsection"><div className="list-heading"><div><span className="eyebrow">YOUR LIBRARY</span><h3>Saved flashcard sets</h3></div></div>{flashcardSets.length ? <div className="saved-grid">{flashcardSets.slice(0, 6).map(item => <div className="saved-card" key={item.set_id}><button className="saved-card-open" onClick={() => loadFlashcards(item.set_id)}><span className="saved-card-icon">▣</span><strong>{item.title}</strong><small>{item.card_count} cards · {item.topic}</small></button><button className="icon-button danger" aria-label={`Delete ${item.title}`} onClick={() => removeFlashcardSet(item)}>×</button></div>)}</div> : <p className="subtle-empty">Saved flashcard sets will show up here.</p>}</div>
        </section>}

        {page === 'practice' && <section className="tool-page"><div className="page-intro"><span className="eyebrow">PRACTICE MODE</span><h1>Give your knowledge a workout.</h1><p>Add one or more topics. Answers stay hidden until you submit each question.</p></div>
          {!quiz && <div className="tool-card compact-form"><Field label="Subject"><input value={practiceSubject} onChange={event => setPracticeSubject(event.target.value)} placeholder="e.g. Operating Systems" /></Field><Field label="Topics to practise" hint="Separate topics with commas or put each on a new line."><textarea value={practiceTopics} onChange={event => setPracticeTopics(event.target.value)} placeholder="Process scheduling, deadlocks, memory management" rows="4" /></Field><button className="button primary" disabled={quizBusy || !practiceTopics.trim()} onClick={startPractice}>{quizBusy ? 'Building your quiz…' : 'Start a 5-question quiz'} <span>↗</span></button></div>}
          {toolError && <div className="inline-alert" role="alert">{toolError}</div>}
          {quiz && currentQuestion && <div className="quiz-panel"><div className="quiz-topline"><span>QUESTION {quizIndex + 1} OF {quiz.questions.length}</span><span>{answeredCount} answered</span></div><div className="quiz-progress"><i style={{ width: `${(answeredCount / quiz.questions.length) * 100}%` }} /></div><h2>{currentQuestion.question}</h2><div className="quiz-options">{currentQuestion.options.map((option, index) => <button key={option} disabled={currentQuestion.answered} className={`quiz-option${quizChoice === option ? ' picked' : ''}${currentQuestion.answered && currentQuestion.correct_answer === option ? ' correct' : ''}${currentQuestion.answered && quizChoice === option && !currentQuestion.is_correct ? ' incorrect' : ''}`} onClick={() => setQuizChoice(option)}><span>{String.fromCharCode(65 + index)}</span>{option}</button>)}</div>
            {currentQuestion.answered ? <div className={`quiz-feedback${currentQuestion.is_correct ? ' correct' : ' incorrect'}`}><strong>{currentQuestion.is_correct ? 'Correct — nice work.' : `Not quite. Correct answer: ${currentQuestion.correct_answer}`}</strong><p>{currentQuestion.explanation}</p></div> : quizResult && <div className={`quiz-feedback${quizResult.is_correct ? ' correct' : ' incorrect'}`}><strong>{quizResult.is_correct ? 'Correct — nice work.' : `Not quite. Correct answer: ${quizResult.correct_answer}`}</strong><p>{quizResult.explanation}</p></div>}
            <div className="quiz-controls"><button className="button secondary" disabled={quizIndex === 0} onClick={() => goQuestion(quizIndex - 1)}>← Previous</button>{!currentQuestion.answered && <button className="button primary" disabled={!quizChoice || quizBusy} onClick={submitPracticeAnswer}>{quizBusy ? 'Checking…' : 'Submit answer'}</button>}{currentQuestion.answered && quizIndex < quiz.questions.length - 1 && <button className="button primary" onClick={() => goQuestion(quizIndex + 1)}>Next question →</button>}</div>
            {quizComplete && <div className="quiz-summary"><span className="eyebrow">RECORDED RESULT</span><h3>{correctCount} of {quiz.questions.length} correct</h3><p>{Math.round(correctCount / quiz.questions.length * 100)}% accuracy · based on your submitted answers</p><button className="button secondary" onClick={() => { setQuiz(null); setQuizResult(null); setToolError('') }}>Start another quiz</button></div>}
          </div>}
          <div className="progress-card practice-progress"><span className="eyebrow">ALL-TIME PRACTICE</span><h3>Recorded performance</h3>{progress.attempted ? <p><strong>{progress.correct}</strong> correct · <strong>{progress.incorrect}</strong> incorrect · <strong>{progress.accuracy}%</strong> accuracy across {progress.attempted} submitted questions.</p> : <p>No answers have been recorded yet. Your results will appear here after the first question.</p>}</div>
        </section>}

        {page === 'code' && <section className="tool-page"><div className="page-intro"><span className="eyebrow">CODE EXPLAINER</span><h1>Understand what your code is doing.</h1><p>Ramu reviews the code as text and never executes it on the server.</p></div><div className="tool-card code-tool"><div className="form-grid code-controls"><Field label="Language"><select value={language} onChange={event => setLanguage(event.target.value)}>{['Java', 'Python', 'C', 'C++', 'JavaScript'].map(value => <option key={value}>{value}</option>)}</select></Field><Field label="What do you need?"><select value={codeAction} onChange={event => setCodeAction(event.target.value)}><option value="explain">Line-by-line explanation</option><option value="simple">Simpler explanation</option><option value="bugs">Potential bug review</option><option value="io">Example input and output</option></select></Field></div><Field label="Paste your code"><textarea className="code-input" value={code} onChange={event => setCode(event.target.value)} placeholder={`Paste ${language} code here…`} rows="14" spellCheck="false" /></Field><button className="button primary" disabled={toolBusy || !code.trim()} onClick={() => runTool('code')}>{toolBusy ? 'Reviewing code…' : 'Explain code'} <span>↗</span></button>{toolError && <div className="inline-alert" role="alert">{toolError}</div>}{codeResult && <ResultCard text={codeResult} onSave={() => { setToolResult(codeResult); saveToolResult('code') }} />}</div></section>}

        {page === 'study' && <section className="tool-page"><div className="page-intro"><span className="eyebrow">STUDY MATERIAL</span><h1>Notes, quizzes, and viva practice.</h1><p>Keep using the original study tools alongside Ramu’s new learning modes.</p></div><div className="tool-card"><Field label="Study activity"><select value={studyMode} onChange={event => setStudyMode(event.target.value)}><option value="notes">Short notes</option><option value="mcqs">MCQ practice</option><option value="viva">Viva questions</option><option value="summarize">Summarize supplied text</option></select></Field>{studyMode === 'summarize' ? <Field label="Study text"><textarea value={studyText} onChange={event => setStudyText(event.target.value)} placeholder="Paste the text Ramu should summarize…" rows="8" /></Field> : <><Field label="Topic"><input value={topic} onChange={event => setTopic(event.target.value)} placeholder="e.g. Software testing" /></Field>{(studyMode === 'mcqs' || studyMode === 'viva') && <Field label="Number of questions"><select value={studyCount} onChange={event => setStudyCount(Number(event.target.value))}>{[3, 5, 8, 10].map(value => <option key={value} value={value}>{value}</option>)}</select></Field>}</>}<button className="button primary" disabled={toolBusy || (studyMode === 'summarize' ? !studyText.trim() : !topic.trim() && !studyText.trim())} onClick={runExistingStudyTool}>{toolBusy ? 'Preparing…' : 'Create study material'} <span>↗</span></button>{toolError && <div className="inline-alert" role="alert">{toolError}</div>}{toolNotice && <div className="inline-notice" role="status">{toolNotice}</div>}{toolResult && (studyMode === 'mcqs' ? <MCQStudyResult text={toolResult} onSave={() => saveToolResult(studyMode)} /> : <ResultCard text={toolResult} onSave={() => saveToolResult(studyMode)} />)}</div></section>}

        {page === 'simplify' && <section className="tool-page"><div className="page-intro"><span className="eyebrow">SIMPLIFY AN ANSWER</span><h1>Keep the meaning. Make it clearer.</h1><p>Choose a level and Ramu will rewrite the answer without dropping important details.</p></div><div className="tool-card"><Field label="Answer to simplify"><textarea value={sourceAnswer} onChange={event => setSourceAnswer(event.target.value)} placeholder="Paste the answer you want to simplify…" rows="8" /></Field><Field label="Language level"><select value={simplifyLevel} onChange={event => setSimplifyLevel(event.target.value)}><option value="very-simple">Very simple</option><option value="beginner">Beginner</option><option value="intermediate">Intermediate</option><option value="advanced">Advanced</option></select></Field><button className="button primary" disabled={toolBusy || !sourceAnswer.trim()} onClick={() => runTool('simplify')}>{toolBusy ? 'Rewriting…' : 'Simplify answer'} <span>↗</span></button>{toolError && <div className="inline-alert" role="alert">{toolError}</div>}{toolNotice && <div className="inline-notice" role="status">{toolNotice}</div>}{toolResult && <ResultCard text={toolResult} onSave={() => saveToolResult('simplified answer')} />}</div></section>}

        {page === 'compare' && <section className="tool-page"><div className="page-intro"><span className="eyebrow">COMPARE CONCEPTS</span><h1>See how two ideas connect.</h1><p>Get definitions, similarities, differences, and examples in one structured view.</p></div><div className="tool-card"><div className="form-grid"><Field label="First concept"><input value={topicA} onChange={event => setTopicA(event.target.value)} placeholder="e.g. TCP" /></Field><Field label="Second concept"><input value={topicB} onChange={event => setTopicB(event.target.value)} placeholder="e.g. UDP" /></Field></div><button className="button primary" disabled={toolBusy || !topicA.trim() || !topicB.trim()} onClick={() => runTool('compare')}>{toolBusy ? 'Comparing…' : 'Compare topics'} <span>↗</span></button>{toolError && <div className="inline-alert" role="alert">{toolError}</div>}{toolNotice && <div className="inline-notice" role="status">{toolNotice}</div>}{toolResult && <ResultCard text={toolResult} onSave={() => saveToolResult('compare')} />}</div></section>}

        {page === 'saved' && <section className="tool-page"><div className="page-intro"><span className="eyebrow">YOUR LIBRARY</span><h1>Saved for later.</h1><p>Answers and flashcard sets you’ve chosen to keep.</p></div><div className="search-bar"><span>⌕</span><input value={search} onChange={event => { setSearch(event.target.value); loadSaved(event.target.value).catch(problem => setError(problem.message)) }} placeholder="Search saved items…" aria-label="Search saved items" /></div><div className="saved-section"><h2>Saved answers <span>{bookmarks.length}</span></h2>{bookmarks.length ? <div className="bookmark-list">{bookmarks.map(item => <article className="bookmark-card" key={item.bookmark_id}><div className="bookmark-meta"><span className="saved-card-icon">☆</span><strong>{item.title}</strong><small>{new Date(item.created_at).toLocaleDateString()}</small></div><div className="bookmark-content"><Markdown>{item.content}</Markdown></div><div className="bookmark-actions"><button className="button ghost" onClick={async () => { try { await navigator.clipboard.writeText(item.content); setNotice('Saved content copied.') } catch { setError('Clipboard access is unavailable.') } }}>Copy</button><button className="button ghost danger-text" onClick={() => removeBookmark(item)}>Remove</button></div></article>)}</div> : <EmptyState icon="☆" title={search ? 'No saved answer matches' : 'Nothing saved yet'} detail={search ? 'Try a different search.' : 'Use Save on an answer to keep it in your library.'} action={!search ? 'Ask Ramu a question' : undefined} onAction={() => go('chat')} />}</div><div className="saved-section"><h2>Flashcard sets <span>{flashcardSets.length}</span></h2>{flashcardSets.length ? <div className="saved-grid">{flashcardSets.map(item => <div className="saved-card" key={item.set_id}><button className="saved-card-open" onClick={() => loadFlashcards(item.set_id)}><span className="saved-card-icon">▣</span><strong>{item.title}</strong><small>{item.card_count} cards · {item.topic}</small></button><button className="icon-button danger" aria-label={`Delete ${item.title}`} onClick={() => removeFlashcardSet(item)}>×</button></div>)}</div> : <EmptyState icon="▣" title="No flashcards saved" detail="Generate a set and save it to review it here." action="Make flashcards" onAction={() => go('flashcards')} />}</div></section>}

        {page === 'history' && <section className="tool-page"><div className="page-intro"><span className="eyebrow">YOUR CONVERSATIONS</span><h1>Pick up where you left off.</h1><p>Chats are stored in this app’s local SQLite database and remain after a refresh.</p></div><div className="search-bar"><span>⌕</span><input value={search} onChange={event => { setSearch(event.target.value); loadSessions(event.target.value).catch(problem => setError(problem.message)) }} placeholder="Search conversations…" aria-label="Search conversations" /></div>{matchedSessions.length ? <div className="history-list">{matchedSessions.map(item => <article className={`history-card${item.id === activeSession ? ' current' : ''}`} key={item.id}><button className="history-open" onClick={() => openChat(item.id)}><span className="history-icon">◌</span><span><strong>{item.title || 'New chat'}</strong><small>{plainPreview(item.preview) || 'No messages yet'} · {new Date(item.last_activity_at || item.created_at).toLocaleString()}</small></span></button><div className="history-actions"><button className="icon-button" onClick={() => renameChat(item)} aria-label={`Rename ${item.title}`}>✎</button><button className="icon-button danger" onClick={() => deleteChat(item)} aria-label={`Delete ${item.title}`}>×</button></div></article>)}</div> : <EmptyState icon="◷" title={search ? 'No conversation matches' : 'No conversations yet'} detail={search ? 'Try another search.' : 'Start a chat with Ramu and it will be saved here.'} action="Start a chat" onAction={newChat} />}</section>}

        {page === 'knowledge' && <section className="tool-page"><div className="page-intro"><span className="eyebrow">SHARED STUDY LIBRARY</span><h1>Give Ramu your study material.</h1><p>Readable text is extracted from common documents, images, code, and data files, then saved in the shared library for everyone using this app.</p></div><div className="knowledge-upload-card"><div><strong>Add study files</strong><small>PDF, images, DOCX, PPTX, ODT, text, code, data, and markup files · up to 8 MB each · scanned PDFs OCR up to 20 pages. Other binary formats may not be readable yet.</small></div><button className="button primary" disabled={knowledgeBusy} onClick={() => fileInput.current?.click()}>{knowledgeBusy ? 'Reading files…' : '＋ Add files'}</button></div>{knowledgeError && <div className="inline-alert" role="alert">{knowledgeError}</div>}{knowledgeNotice && <div className="inline-notice" role="status">{knowledgeNotice}</div>}<div className="knowledge-list-heading"><h2>Shared files</h2><span>{knowledgeDocs.length} {knowledgeDocs.length === 1 ? 'file' : 'files'}</span></div>{knowledgeDocs.length ? <div className="knowledge-list">{knowledgeDocs.map(document => <article className="knowledge-item" key={document.document_id}><span className="knowledge-file-icon">{document.media_type === 'application/pdf' ? 'PDF' : document.media_type.startsWith('image/') ? 'IMG' : document.filename.split('.').pop().toUpperCase()}</span><span className="knowledge-file-copy"><strong>{document.filename}</strong><small>{document.character_count.toLocaleString()} characters extracted · Added {new Date(document.created_at).toLocaleDateString()}</small></span><button className="icon-button danger" onClick={() => deleteKnowledge(document)} aria-label={`Remove ${document.filename}`}>×</button></article>)}</div> : <EmptyState icon="▱" title="No shared files yet" detail="Add class notes, syllabus pages, or reference images to make them searchable by Ramu." action="Add a file" onAction={() => fileInput.current?.click()} />}</section>}

        {page === 'settings' && <section className="tool-page"><div className="page-intro"><span className="eyebrow">PREFERENCES</span><h1>Make Ramu feel right for you.</h1><p>These settings are stored in this browser and do not affect your account or provider settings.</p></div><div className="settings-card"><div className="settings-row"><span><strong>Appearance</strong><small>Choose a light or dark workspace.</small></span><button className="button secondary" onClick={() => setTheme(value => value === 'light' ? 'dark' : 'light')}>{theme === 'light' ? '☾ Dark theme' : '☀ Light theme'}</button></div><div className="settings-row"><span><strong>Learning level</strong><small>Ramu adapts the detail in generated explanations.</small></span><select value={difficulty} onChange={event => setDifficulty(event.target.value)}><option value="BEGINNER">Beginner</option><option value="INTERMEDIATE">Intermediate</option><option value="ADVANCED">Advanced</option></select></div><div className="settings-note"><span>🔒</span><p>Provider API keys remain on the backend. Ramu never runs pasted code on the server.</p></div></div></section>}
      </div>
    </main>
  </div>
}

function ResultCard({ text, onSave }) {
  return <article className="result-card"><div className="result-heading"><span className="assistant-orb small-orb">R</span><div><span className="eyebrow">RAMU’S RESPONSE</span><small>Generated for your study request</small></div><button className="button ghost" onClick={onSave}>☆ Save</button></div><Markdown>{text}</Markdown></article>
}

function parseQuestionList(text) {
  try {
    const parsed = JSON.parse(text)
    if (Array.isArray(parsed)) return parsed
    if (Array.isArray(parsed.questions)) return parsed.questions
  } catch {}
  return null
}

function AssistantContent({ text }) {
  const questions = parseQuestionList(text)
  if (questions?.length) return <MCQStudyResult text={text} />
  const match = String(text).match(/```ramu-graph\s*([\s\S]*?)```/i)
  if (!match) return <Markdown>{text}</Markdown>
  try {
    const graph = JSON.parse(match[1])
    if (!graph || typeof graph.title !== 'string' || !Array.isArray(graph.nodes) || !Array.isArray(graph.edges)
        || graph.nodes.length < 2 || graph.nodes.length > 12 || graph.edges.length > 30
        || graph.nodes.some(node => !node || typeof node.id !== 'string' || typeof node.label !== 'string')
        || graph.edges.some(edge => !edge || typeof edge.from !== 'string' || typeof edge.to !== 'string')) return <Markdown>{text}</Markdown>
    const diagram = { ...graph, type: 'weighted-graph' }
    const before = text.slice(0, match.index).trim()
    const after = text.slice(match.index + match[0].length).trim()
    return <>{before && <Markdown>{before}</Markdown>}<DiagramPreview diagram={diagram} />{after && <Markdown>{after}</Markdown>}</>
  } catch { return <Markdown>{text}</Markdown> }
}

function MCQStudyResult({ text, onSave }) {
  const questions = parseQuestionList(text) || []
  const [answers, setAnswers] = useState({})
  if (!questions.length) return <Markdown>{text}</Markdown>
  const correct = Object.entries(answers).filter(([index, value]) => questions[Number(index)]?.answer === value).length
  return <div className="legacy-mcq-list"><div className="legacy-mcq-header"><strong>{questions.length} practice questions</strong>{Object.keys(answers).length === questions.length && <span>Score {correct}/{questions.length}</span>}</div>{questions.map((item, index) => <article className="legacy-mcq" key={`${index}-${item.question}`}><h3><span>Q{index + 1}</span>{item.question}</h3><div className="legacy-options">{item.options.map((option, optionIndex) => <button key={option} disabled={answers[index] !== undefined} className={`${answers[index] === option ? option === item.answer ? 'correct' : 'incorrect' : answers[index] !== undefined && option === item.answer ? 'correct' : ''}`} onClick={() => setAnswers(previous => ({ ...previous, [index]: option }))}><b>{String.fromCharCode(65 + optionIndex)}</b>{option}</button>)}</div>{answers[index] !== undefined && <div className="legacy-explanation"><strong>{answers[index] === item.answer ? 'Correct' : `Answer: ${item.answer}`}</strong><p>{item.explanation}</p></div>}</article>)}{onSave && <button className="button ghost" onClick={onSave}>☆ Save these questions</button>}</div>
}
