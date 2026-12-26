import { useEffect, useRef, useState, type DragEvent, type FormEvent } from 'react'
import { BrowserRouter, Navigate, NavLink, Route, Routes, useNavigate, useParams } from 'react-router-dom'
import {
  Archive, ArrowLeft, ArrowRight, Bot, ChevronRight,
  FileCheck2, FileText, LayoutDashboard, LogOut, Menu, MessageSquare,
  Search, Settings, Sparkles, Trash2, UploadCloud, X,
} from 'lucide-react'
import './App.css'
import { AuthProvider, useAuth } from './context/AuthContext'
import api from './services/api'
import type {
  ComparisonReport, Conversation, DocumentItem, Summary,
} from './types'

function Protected({ children }: { children: React.ReactNode }) {
  const { user } = useAuth()
  return user ? <>{children}</> : <Navigate to="/login" replace />
}

function PublicOnly({ children }: { children: React.ReactNode }) {
  const { user } = useAuth()
  return user ? <Navigate to="/app" replace /> : <>{children}</>
}

function Loading({ label = 'Loading...' }: { label?: string }) {
  return <div className="loading"><span className="spinner" />{label}</div>
}

function ErrorBox({ message, onClose }: { message: string; onClose?: () => void }) {
  if (!message) return null
  return <div className="error-box"><span>{message}</span>{onClose && <button onClick={onClose}><X size={16} /></button>}</div>
}

function Brand({ compact = false }: { compact?: boolean }) {
  return (
    <div className={`brand ${compact ? 'compact' : ''}`}>
      <span className="brand-mark"><FileText size={20} /></span>
      {!compact && <span>IntelliDocs</span>}
    </div>
  )
}

function Landing() {
  const navigate = useNavigate()
  return (
    <main className="landing">
      <nav className="landing-nav">
        <Brand />
        <div className="nav-actions">
          <button className="button ghost" onClick={() => navigate('/login')}>Log in</button>
          <button className="button primary" onClick={() => navigate('/register')}>Get started</button>
        </div>
      </nav>
      <section className="hero-section">
        <div className="hero-copy">
          <span className="eyebrow"><Sparkles size={15} /> AI-powered document intelligence</span>
          <h1>Understand every document.<br /><em>In an instant.</em></h1>
          <p>Summarize complex PDFs, ask grounded questions, and compare documents with an assistant that cites the source.</p>
          <div className="hero-actions">
            <button className="button primary large" onClick={() => navigate('/register')}>Start for free <ArrowRight size={17} /></button>
            <button className="button secondary large" onClick={() => navigate('/login')}>View dashboard</button>
          </div>
        </div>
        <div className="hero-demo">
          <div className="demo-window">
            <div className="demo-sidebar">
              <Brand compact />
              <span className="demo-icon active"><LayoutDashboard size={18} /></span>
              <span className="demo-icon"><FileText size={18} /></span>
              <span className="demo-icon"><MessageSquare size={18} /></span>
            </div>
            <div className="demo-content">
              <div className="demo-top"><span>Q3 Market Report.pdf</span><span className="status-dot" /></div>
              <div className="demo-summary">
                <div className="demo-label">AI SUMMARY</div>
                <h3>Market expansion remained strong</h3>
                <p>Revenue growth was driven by enterprise adoption and improved retention across North America.</p>
                <div className="demo-points">
                  <span /><span /><span />
                </div>
              </div>
              <div className="demo-chat">
                <div className="demo-question">What were the key findings?</div>
                <div className="demo-answer"><Bot size={15} /> Revenue increased 18% year-over-year.<small>Source: Page 12</small></div>
              </div>
            </div>
          </div>
        </div>
      </section>
      <section className="features">
        <article><span className="feature-icon"><Sparkles /></span><h3>Intelligent summaries</h3><p>Turn long reports into clear, structured insights in seconds.</p></article>
        <article><span className="feature-icon"><MessageSquare /></span><h3>Grounded document chat</h3><p>Ask questions and receive answers with real page references.</p></article>
        <article><span className="feature-icon"><Archive /></span><h3>Smart comparison</h3><p>Spot similarities, changes, missing sections, and key differences.</p></article>
      </section>
    </main>
  )
}

function AuthPage({ mode }: { mode: 'login' | 'register' }) {
  const { login, register } = useAuth()
  const navigate = useNavigate()
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [confirm, setConfirm] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const submit = async (event: FormEvent) => {
    event.preventDefault()
    setError('')
    if (mode === 'register' && password !== confirm) return setError('Passwords do not match')
    setSubmitting(true)
    try {
      if (mode === 'register') await register(name, email, password)
      else await login(email, password)
      navigate('/app')
    } catch (err: unknown) {
      const response = (err as { response?: { data?: { detail?: string } } }).response
      setError(response?.data?.detail || 'Unable to complete authentication')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="auth-page">
      <div className="auth-aside"><Brand /><div><span className="eyebrow">Intelligent reading</span><h2>From pages to answers.</h2><p>Explore documents with AI grounded in your source material.</p></div></div>
      <div className="auth-panel">
        <button className="back-button" onClick={() => navigate('/')}><ArrowLeft size={17} /> Back</button>
        <form className="auth-form" onSubmit={submit}>
          <h1>{mode === 'login' ? 'Welcome back' : 'Create your account'}</h1>
          <p>{mode === 'login' ? 'Continue to your document workspace.' : 'Start understanding documents with AI.'}</p>
          <ErrorBox message={error} onClose={() => setError('')} />
          {mode === 'register' && <label>Full name<input value={name} onChange={e => setName(e.target.value)} placeholder="Alex Morgan" required /></label>}
          <label>Email address<input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="you@example.com" required /></label>
          <label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} placeholder="At least 8 characters" required /></label>
          {mode === 'register' && <label>Confirm password<input type="password" value={confirm} onChange={e => setConfirm(e.target.value)} placeholder="Repeat password" required /></label>}
          <button className="button primary wide" disabled={submitting}>{submitting ? 'Please wait...' : mode === 'login' ? 'Log in' : 'Create account'}<ArrowRight size={17} /></button>
          <div className="auth-switch">{mode === 'login' ? 'New to IntelliDocs?' : 'Already have an account?'} <button type="button" onClick={() => navigate(mode === 'login' ? '/register' : '/login')}>{mode === 'login' ? 'Create account' : 'Log in'}</button></div>
        </form>
      </div>
    </main>
  )
}

function AppShell() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [menuOpen, setMenuOpen] = useState(false)

  const signOut = () => { logout(); navigate('/') }
  return (
    <div className="app-shell">
      <aside className={`sidebar ${menuOpen ? 'open' : ''}`}>
        <Brand />
        <button className="sidebar-close" onClick={() => setMenuOpen(false)}><X size={18} /></button>
        <nav>
          <NavLink to="/app" end><LayoutDashboard size={19} />Dashboard</NavLink>
          <NavLink to="/app/documents"><FileText size={19} />My documents</NavLink>
          <NavLink to="/app/upload"><UploadCloud size={19} />Upload</NavLink>
          <NavLink to="/app/compare"><Archive size={19} />Compare</NavLink>
        </nav>
        <div className="sidebar-bottom">
          <NavLink to="/app/profile"><Settings size={19} />Settings</NavLink>
          <button onClick={signOut}><LogOut size={19} />Log out</button>
        </div>
      </aside>
      {menuOpen && <button className="sidebar-overlay" aria-label="Close menu" onClick={() => setMenuOpen(false)} />}
      <div className="app-main">
        <header className="topbar">
          <button className="menu-button" onClick={() => setMenuOpen(true)}><Menu size={20} /></button>
          <div className="topbar-search"><Search size={17} /><span>Search documents</span></div>
          <button className="avatar" onClick={() => navigate('/app/profile')} title={user?.name}>{user?.name?.charAt(0).toUpperCase()}</button>
        </header>
        <div className="page-content"><Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/documents" element={<DocumentsPage />} />
          <Route path="/upload" element={<UploadPage />} />
          <Route path="/document/:documentId" element={<AnalysisPage />} />
          <Route path="/compare" element={<ComparePage />} />
          <Route path="/profile" element={<ProfilePage />} />
        </Routes></div>
      </div>
    </div>
  )
}

function useDocuments() {
  const [documents, setDocuments] = useState<DocumentItem[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const fetchDocuments = () => api.get<DocumentItem[]>('/api/documents/').then(response => response.data)
  const reportError = (err: unknown) => {
    setError((err as { response?: { data?: { detail?: string } } }).response?.data?.detail || 'Unable to load documents')
  }
  const refresh = async () => {
    setLoading(true)
    try {
      setDocuments(await fetchDocuments())
    } catch (err: unknown) {
      reportError(err)
    } finally {
      setLoading(false)
    }
  }
  useEffect(() => {
    let active = true
    void fetchDocuments().then(data => {
      if (active) {
        setDocuments(data)
        setLoading(false)
      }
    }).catch((err: unknown) => {
      if (active) {
        reportError(err)
        setLoading(false)
      }
    })
    return () => { active = false }
  }, [])
  return { documents, loading, error, refresh, setError }
}

function PageHeading({ eyebrow, title, action }: { eyebrow?: string; title: string; action?: React.ReactNode }) {
  return <div className="page-heading"><div>{eyebrow && <span className="eyebrow">{eyebrow}</span>}<h1>{title}</h1></div>{action}</div>
}

function Dashboard() {
  const navigate = useNavigate()
  const { user } = useAuth()
  const { documents, loading } = useDocuments()
  return (
    <main>
      <PageHeading eyebrow="Workspace" title={`Welcome back, ${user?.name?.split(' ')[0] || 'there'}`} action={<button className="button primary" onClick={() => navigate('/app/upload')}><UploadCloud size={17} />Upload document</button>} />
      <section className="stats-grid">
        <article className="stat-card"><span className="stat-icon blue"><FileText /></span><div><strong>{documents.length}</strong><p>Total documents</p></div></article>
        <article className="stat-card"><span className="stat-icon purple"><MessageSquare /></span><div><strong>AI Chat</strong><p>Ready to analyze</p></div></article>
        <article className="stat-card"><span className="stat-icon green"><FileCheck2 /></span><div><strong>{documents.filter(d => d.processing_status === 'ready').length}</strong><p>Processed files</p></div></article>
      </section>
      <section className="dashboard-grid">
        <article className="panel recent-panel">
          <div className="panel-heading"><div><span className="eyebrow">Library</span><h2>Recent documents</h2></div><button className="text-button" onClick={() => navigate('/app/documents')}>View all <ChevronRight size={15} /></button></div>
          {loading ? <Loading /> : documents.length === 0 ? <div className="empty-state"><FileText /><h3>No documents yet</h3><p>Upload a PDF to generate summaries and start a conversation.</p><button className="button primary" onClick={() => navigate('/app/upload')}>Upload PDF</button></div> :
            <div className="document-rows">{documents.slice(0, 5).map(document => <button className="document-row" key={document.id} onClick={() => navigate(`/app/document/${document.id}`)}><span className="file-icon"><FileText size={19} /></span><span className="document-name"><strong>{document.filename}</strong><small>{document.page_count} pages · {document.word_count.toLocaleString()} words</small></span><span className={`status ${document.processing_status}`}>{document.processing_status}</span><ChevronRight size={16} /></button>)}</div>}
        </article>
        <article className="panel quick-panel">
          <div className="panel-heading"><div><span className="eyebrow">Quick actions</span><h2>Start an analysis</h2></div></div>
          <button onClick={() => navigate('/app/upload')}><UploadCloud /><span><strong>Upload document</strong><small>Start from a PDF</small></span><ChevronRight /></button>
          <button onClick={() => navigate('/app/documents')}><Bot /><span><strong>Chat with document</strong><small>Ask grounded questions</small></span><ChevronRight /></button>
          <button onClick={() => navigate('/app/compare')}><Archive /><span><strong>Compare documents</strong><small>Find important changes</small></span><ChevronRight /></button>
        </article>
      </section>
    </main>
  )
}

function UploadPage() {
  const navigate = useNavigate()
  const [file, setFile] = useState<File | null>(null)
  const [dragging, setDragging] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [error, setError] = useState('')

  const selectFile = (selected?: File) => {
    if (!selected) return
    setError('')
    if (!selected.name.toLowerCase().endsWith('.pdf')) return setError('Please select a PDF document')
    setFile(selected)
  }
  const drop = (event: DragEvent<HTMLDivElement>) => {
    event.preventDefault()
    setDragging(false)
    selectFile(event.dataTransfer.files[0])
  }
  const upload = async () => {
    if (!file) return
    setUploading(true)
    setError('')
    const form = new FormData()
    form.append('file', file)
    try {
      const response = await api.post('/api/documents/upload', form)
      navigate(`/app/document/${response.data.id}`)
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } }).response?.data?.detail || 'Upload failed')
    } finally {
      setUploading(false)
    }
  }
  return (
    <main>
      <PageHeading eyebrow="Document library" title="Upload document" />
      <section className="upload-layout">
        <div className={`dropzone ${dragging ? 'dragging' : ''}`} onDragOver={event => { event.preventDefault(); setDragging(true) }} onDragLeave={() => setDragging(false)} onDrop={drop}>
          <input id="pdf-file" type="file" accept=".pdf,application/pdf" onChange={event => selectFile(event.target.files?.[0])} />
          <label htmlFor="pdf-file" className="dropzone-content">
            <span className="upload-icon"><UploadCloud /></span>
            <h2>{file ? file.name : 'Drop your PDF here'}</h2>
            <p>{file ? `${(file.size / 1024 / 1024).toFixed(2)} MB` : 'or click to browse files'}</p>
            <span className="button secondary">{file ? 'Choose another file' : 'Browse files'}</span>
          </label>
        </div>
        <aside className="upload-guide">
          <h3>Upload requirements</h3>
          <ul><li><span>1</span>PDF format only</li><li><span>2</span>Maximum 20 MB</li><li><span>3</span>Text must be extractable</li></ul>
          <div className="ocr-note"><FileCheck2 /><p><strong>Scanned PDFs</strong><br />OCR is required if no text can be extracted.</p></div>
        </aside>
      </section>
      <ErrorBox message={error} onClose={() => setError('')} />
      {file && <button className="button primary upload-button" onClick={upload} disabled={uploading}>{uploading ? 'Processing document...' : 'Upload and analyze'}<ArrowRight size={17} /></button>}
    </main>
  )
}

function DocumentsPage() {
  const navigate = useNavigate()
  const { documents, loading, error, setError, refresh } = useDocuments()
  const remove = async (id: number) => {
    if (!window.confirm('Delete this document and its conversation history?')) return
    try {
      await api.delete(`/api/documents/${id}`)
      await refresh()
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } }).response?.data?.detail || 'Unable to delete document')
    }
  }
  return (
    <main>
      <PageHeading eyebrow="Document library" title="My documents" action={<button className="button primary" onClick={() => navigate('/app/upload')}><UploadCloud size={17} />Upload</button>} />
      <ErrorBox message={error} onClose={() => setError('')} />
      {loading ? <Loading /> : (
        <section className="panel document-table">
          <div className="table-head"><span>Name</span><span>Pages</span><span>Uploaded</span><span>Status</span><span /></div>
          {documents.length === 0 ? <div className="empty-state"><FileText /><h3>No documents</h3><button className="button primary" onClick={() => navigate('/app/upload')}>Upload PDF</button></div> :
            documents.map(document => <div className="table-row" key={document.id}>
              <button className="table-name" onClick={() => navigate(`/app/document/${document.id}`)}><span className="file-icon"><FileText size={18} /></span><strong>{document.filename}</strong></button>
              <span>{document.page_count}</span><span>{new Date(document.created_at).toLocaleDateString()}</span><span className={`status ${document.processing_status}`}>{document.processing_status}</span>
              <span className="row-actions"><button title="Open" onClick={() => navigate(`/app/document/${document.id}`)}><ChevronRight size={17} /></button><button title="Delete" onClick={() => void remove(document.id)}><Trash2 size={17} /></button></span>
            </div>)}
        </section>
      )}
    </main>
  )
}

function AnalysisPage() {
  const { documentId } = useParams()
  const id = Number(documentId)
  const [document, setDocument] = useState<DocumentItem | null>(null)
  const [summaryMode, setSummaryMode] = useState<'short' | 'detailed'>('short')
  const [summary, setSummary] = useState<Summary | null>(null)
  const [conversation, setConversation] = useState<Conversation | null>(null)
  const [question, setQuestion] = useState('')
  const [loadingSummary, setLoadingSummary] = useState(false)
  const [loadingChat, setLoadingChat] = useState(false)
  const [error, setError] = useState('')
  const messagesEnd = useRef<HTMLDivElement>(null)

  useEffect(() => {
    void (async () => {
      try {
        const [docResponse, conversationsResponse] = await Promise.all([
          api.get(`/api/documents/${id}`),
          api.get(`/api/documents/${id}/conversations`),
        ])
        setDocument(docResponse.data)
        if (conversationsResponse.data[0]) {
          const response = await api.get(`/api/conversations/${conversationsResponse.data[0].id}`)
          setConversation(response.data)
        }
      } catch (err: unknown) {
        setError((err as { response?: { data?: { detail?: string } } }).response?.data?.detail || 'Unable to load document')
      }
    })()
  }, [id])

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: 'smooth' })
  }, [conversation?.messages, loadingChat])

  const generateSummary = async (mode: 'short' | 'detailed' = summaryMode) => {
    setSummaryMode(mode)
    setLoadingSummary(true)
    setError('')
    try {
      const response = await api.post(`/api/documents/${id}/summary`, { mode })
      setSummary(response.data.summary)
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } }).response?.data?.detail || 'Unable to generate summary')
    } finally {
      setLoadingSummary(false)
    }
  }

  const sendQuestion = async (event: FormEvent) => {
    event.preventDefault()
    if (!question.trim()) return
    const sentQuestion = question.trim()
    setQuestion('')
    setLoadingChat(true)
    setError('')
    try {
      const response = await api.post(`/api/documents/${id}/chat`, {
        question: sentQuestion,
        conversation_id: conversation?.id,
      })
      const conversationResponse = await api.get(`/api/conversations/${response.data.conversation_id}`)
      setConversation(conversationResponse.data)
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } }).response?.data?.detail || 'Unable to answer question')
    } finally {
      setLoadingChat(false)
    }
  }

  const clearConversation = async () => {
    if (conversation?.id) {
      try {
        await api.delete(`/api/conversations/${conversation.id}`)
      } catch (err: unknown) {
        setError((err as { response?: { data?: { detail?: string } } }).response?.data?.detail || 'Unable to clear conversation')
        return
      }
    }
    setConversation(null)
  }

  if (!document && !error) return <Loading label="Loading document..." />
  if (!document) return <ErrorBox message={error} />

  return (
    <main className="analysis-page">
      <PageHeading eyebrow="Document analysis" title={document.filename} action={<button className="button secondary" onClick={() => generateSummary()} disabled={loadingSummary}>{loadingSummary ? 'Generating...' : 'Generate summary'}<Sparkles size={16} /></button>} />
      <ErrorBox message={error} onClose={() => setError('')} />
      <div className="analysis-meta"><span><FileText size={16} />{document.page_count} pages</span><span>{document.word_count.toLocaleString()} words</span><span className={`status ${document.processing_status}`}>{document.processing_status}</span></div>
      <section className="analysis-grid">
        <article className="panel summary-panel">
          <div className="panel-heading"><div><span className="eyebrow">AI Summary</span><h2>Key insights</h2></div><div className="segmented"><button className={summaryMode === 'short' ? 'active' : ''} onClick={() => void generateSummary('short')}>Short</button><button className={summaryMode === 'detailed' ? 'active' : ''} onClick={() => void generateSummary('detailed')}>Detailed</button></div></div>
          {loadingSummary ? <Loading label="Analyzing document..." /> : !summary ? <div className="summary-placeholder"><Sparkles /><h3>Create an intelligent summary</h3><p>Get the overview, findings, and conclusions from this document.</p><button className="button primary" onClick={() => void generateSummary('short')}>Generate summary</button></div> : (
            <div className="summary-content">
              <section><h3>Document overview</h3><p>{summary.overview}</p></section>
              <section><h3>Main topic</h3><p>{summary.main_topic}</p></section>
              <section><h3>Important points</h3><ul>{summary.important_points.map((item, index) => <li key={index}>{item}</li>)}</ul></section>
              <section><h3>Key findings</h3><ul>{summary.key_findings.map((item, index) => <li key={index}>{item}</li>)}</ul></section>
              <section><h3>Conclusions</h3><ul>{summary.conclusions.map((item, index) => <li key={index}>{item}</li>)}</ul></section>
            </div>
          )}
        </article>
        <article className="panel chat-panel">
          <div className="panel-heading"><div><span className="eyebrow">Document chat</span><h2>Ask IntelliDocs</h2></div><button className="icon-button" title="Clear conversation" onClick={() => void clearConversation()}><Trash2 size={16} /></button></div>
          <div className="chat-messages">
            {!conversation?.messages.length && <div className="chat-welcome"><span><Bot /></span><h3>Ask about this document</h3><p>Answers are grounded in the extracted PDF content and include source pages.</p></div>}
            {conversation?.messages.map(message => (
              <div className={`chat-message ${message.role}`} key={message.id}>
                {message.role === 'assistant' && <span className="message-avatar"><Bot size={15} /></span>}
                <div><p>{message.content}</p>{message.role === 'assistant' && message.source_references?.length > 0 && <div className="sources">{message.source_references.map((source, index) => <details key={index}><summary>Page {source.page}</summary><p>{source.excerpt}</p></details>)}</div>}</div>
              </div>
            ))}
            {loadingChat && <div className="chat-message assistant"><span className="message-avatar"><Bot size={15} /></span><div className="typing"><i /><i /><i /></div></div>}
            <div ref={messagesEnd} />
          </div>
          <form className="chat-input" onSubmit={sendQuestion}><input value={question} onChange={event => setQuestion(event.target.value)} placeholder="Ask a question about this document..." /><button disabled={loadingChat || !question.trim()}><ArrowRight size={17} /></button></form>
        </article>
      </section>
    </main>
  )
}

function ComparePage() {
  const { documents, loading } = useDocuments()
  const [firstId, setFirstId] = useState('')
  const [secondId, setSecondId] = useState('')
  const [report, setReport] = useState<ComparisonReport | null>(null)
  const [names, setNames] = useState<{ first: string; second: string } | null>(null)
  const [comparing, setComparing] = useState(false)
  const [error, setError] = useState('')

  const compare = async () => {
    if (!firstId || !secondId) return setError('Select both documents')
    if (firstId === secondId) return setError('Choose two different documents')
    setComparing(true)
    setError('')
    try {
      const response = await api.post('/api/compare', {
        first_document_id: Number(firstId),
        second_document_id: Number(secondId),
      })
      setReport(response.data.report)
      setNames({ first: response.data.first_document.filename, second: response.data.second_document.filename })
    } catch (err: unknown) {
      setError((err as { response?: { data?: { detail?: string } } }).response?.data?.detail || 'Unable to compare documents')
    } finally {
      setComparing(false)
    }
  }

  const section = (title: string, items: string[]) => items?.length ? <section><h3>{title}</h3><ul>{items.map((item, index) => <li key={index}>{item}</li>)}</ul></section> : null
  return (
    <main>
      <PageHeading eyebrow="Document intelligence" title="Compare documents" />
      <section className="compare-selectors">
        <div><label>First document<select value={firstId} onChange={event => setFirstId(event.target.value)}><option value="">Select document</option>{documents.map(document => <option key={document.id} value={document.id}>{document.filename}</option>)}</select></label></div>
        <span className="compare-arrow"><ArrowRight /></span>
        <div><label>Second document<select value={secondId} onChange={event => setSecondId(event.target.value)}><option value="">Select document</option>{documents.map(document => <option key={document.id} value={document.id}>{document.filename}</option>)}</select></label></div>
        <button className="button primary" onClick={() => void compare()} disabled={comparing || loading}>{comparing ? 'Comparing...' : 'Compare'}<Sparkles size={16} /></button>
      </section>
      <ErrorBox message={error} onClose={() => setError('')} />
      {!report ? <div className="compare-placeholder"><span><Archive /></span><h2>Ready for comparison</h2><p>Select two uploaded PDFs to identify meaningful similarities and differences.</p></div> : (
        <section className="comparison-report">
          <div className="report-banner"><div><span className="eyebrow">Comparison report</span><h2>{names?.first} vs {names?.second}</h2></div><span className="ai-badge"><Sparkles size={14} />AI generated</span></div>
          <div className="report-overview"><h3>Overall comparison</h3><p>{report.overview}</p></div>
          <div className="report-grid">
            {section('Similarities', report.similarities)}
            {section('Important differences', report.differences)}
            {section('Changed information', report.changed_information)}
            {section('Missing or additional sections', report.missing_or_additional)}
            {section('Important changes', report.important_changes)}
          </div>
          <div className="report-conclusion"><h3>Conclusion</h3><p>{report.conclusion}</p></div>
        </section>
      )}
    </main>
  )
}

function ProfilePage() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const signOut = () => { logout(); navigate('/') }
  return (
    <main>
      <PageHeading eyebrow="Account" title="Profile & settings" />
      <section className="profile-grid">
        <article className="panel profile-card"><div className="profile-avatar">{user?.name.charAt(0).toUpperCase()}</div><h2>{user?.name}</h2><p>{user?.email}</p><span className="member-badge">IntelliDocs member</span></article>
        <article className="panel account-card"><div className="panel-heading"><div><span className="eyebrow">Account details</span><h2>User information</h2></div></div><dl><div><dt>Full name</dt><dd>{user?.name}</dd></div><div><dt>Email address</dt><dd>{user?.email}</dd></div><div><dt>Member since</dt><dd>{user?.created_at ? new Date(user.created_at).toLocaleDateString() : 'Today'}</dd></div></dl><button className="button danger" onClick={signOut}><LogOut size={17} />Log out</button></article>
      </section>
    </main>
  )
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Landing />} />
      <Route path="/login" element={<PublicOnly><AuthPage mode="login" /></PublicOnly>} />
      <Route path="/register" element={<PublicOnly><AuthPage mode="register" /></PublicOnly>} />
      <Route path="/app/*" element={<Protected><AppShell /></Protected>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}

export default function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <AppRoutes />
      </AuthProvider>
    </BrowserRouter>
  )
}
