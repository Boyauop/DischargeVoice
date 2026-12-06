import { useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import { askAssistant, fetchDischargePlan } from './api'
import type { ChatMessage, DischargePlan } from './types'
import './index.css'

const suggestedQuestions = [
  'What medications should I take?',
  'When is my next appointment?',
  'What warning signs should I watch for?',
  'How should I care for my wound?',
]

function formatDate(value?: string | null): string {
  if (!value) return 'Not provided'
  return value
}

function App() {
  const [token, setToken] = useState('patient-token')
  const [patientId, setPatientId] = useState('p1')
  const [isAuthenticated, setIsAuthenticated] = useState(false)

  const [plan, setPlan] = useState<DischargePlan | null>(null)
  const [planLoading, setPlanLoading] = useState(false)
  const [planError, setPlanError] = useState<string | null>(null)

  const [question, setQuestion] = useState('')
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([])
  const [conversationId, setConversationId] = useState<string | undefined>()
  const [assistantLoading, setAssistantLoading] = useState(false)
  const [assistantError, setAssistantError] = useState<string | null>(null)

  const canSend = question.trim().length > 0 && !assistantLoading && isAuthenticated

  const aiUnavailable = useMemo(
    () => chatMessages.find((message) => message.role === 'assistant' && message.text.includes('AI service is unavailable')),
    [chatMessages],
  )

  async function handleSignIn(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    setPlanLoading(true)
    setPlanError(null)

    try {
      const loadedPlan = await fetchDischargePlan(token.trim(), patientId.trim())
      setPlan(loadedPlan)
      setIsAuthenticated(true)
    } catch (error) {
      setIsAuthenticated(false)
      setPlan(null)
      setPlanError(error instanceof Error ? error.message : 'Unable to authenticate and load plan.')
    } finally {
      setPlanLoading(false)
    }
  }

  function resetConversation() {
    setChatMessages([])
    setConversationId(undefined)
    setAssistantError(null)
    setQuestion('')
  }

  async function submitQuestion(text: string) {
    if (!text.trim() || !isAuthenticated) return

    const now = new Date().toISOString()
    const userMessage: ChatMessage = {
      id: `${Date.now()}-user`,
      role: 'user',
      text,
      timestamp: now,
    }

    setChatMessages((messages) => [...messages, userMessage])
    setAssistantLoading(true)
    setAssistantError(null)
    setQuestion('')

    try {
      const response = await askAssistant(token.trim(), patientId.trim(), text, conversationId)
      const assistantMessage: ChatMessage = {
        id: `${Date.now()}-assistant`,
        role: 'assistant',
        text: response.answer,
        timestamp: response.timestamp,
        source: response.source,
      }
      setConversationId(response.conversation_id)
      setChatMessages((messages) => [...messages, assistantMessage])
    } catch (error) {
      setAssistantError(error instanceof Error ? error.message : 'Assistant request failed.')
    } finally {
      setAssistantLoading(false)
    }
  }

  function handleSend(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    void submitQuestion(question)
  }

  return (
    <main className="app-shell">
      <header className="topbar">
        <div>
          <h1>DischargeVoice Assistant</h1>
          <p>From hospital discharge to safe recovery at home.</p>
        </div>
      </header>

      <section className="card">
        <h2>Patient access</h2>
        <form className="auth-form" onSubmit={handleSignIn}>
          <label>
            Access token
            <input value={token} onChange={(event) => setToken(event.target.value)} placeholder="patient-token" required />
          </label>
          <label>
            Patient ID
            <input value={patientId} onChange={(event) => setPatientId(event.target.value)} placeholder="p1" required />
          </label>
          <button type="submit" disabled={planLoading}>
            {planLoading ? 'Loading...' : 'Load dashboard'}
          </button>
        </form>
        {planError ? <p className="error">{planError}</p> : null}
      </section>

      {!isAuthenticated ? null : (
        <div className="grid">
          <section className="card">
            <h2>My discharge plan</h2>
            {!plan ? (
              <p className="muted">No discharge plan loaded.</p>
            ) : (
              <div className="plan-layout">
                <div>
                  <h3>Summary</h3>
                  <p>{plan.discharge_summary || 'No summary provided.'}</p>
                  <p><strong>Facility:</strong> {plan.facility || 'Not provided'}</p>
                  <p><strong>Professional:</strong> {plan.responsible_professional || 'Not provided'}</p>
                  <p><strong>Discharge date:</strong> {formatDate(plan.discharge_date)}</p>
                </div>

                <div>
                  <h3>Medications</h3>
                  {plan.medications.length === 0 ? (
                    <p className="muted">No medications available.</p>
                  ) : (
                    <ul>
                      {plan.medications.map((medication) => (
                        <li key={`${medication.name}-${medication.dose || ''}`}>
                          <strong>{medication.name}</strong> — {medication.dose || 'Dose not provided'};{' '}
                          {medication.frequency || 'Frequency not provided'}; {medication.timing || 'Timing not provided'}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>

                <div>
                  <h3>Follow-up appointments</h3>
                  {plan.follow_up_appointments.length === 0 ? (
                    <p className="muted">No follow-up appointments available.</p>
                  ) : (
                    <ul>
                      {plan.follow_up_appointments.map((appointment, index) => (
                        <li key={`${appointment.provider}-${index}`}>
                          <strong>{appointment.provider}</strong> — {formatDate(appointment.date)} {appointment.time || ''}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>

                <div>
                  <h3>Warning signs</h3>
                  {plan.warning_signs.length === 0 ? (
                    <p className="muted">No warning signs available.</p>
                  ) : (
                    <ul>
                      {plan.warning_signs.map((warning, index) => (
                        <li key={`${warning.symptom}-${index}`}>
                          <strong>{warning.symptom}</strong> — {warning.action}
                        </li>
                      ))}
                    </ul>
                  )}
                </div>
              </div>
            )}
          </section>

          <section className="card chat-card">
            <div className="chat-header">
              <h2>Ask DischargeVoice</h2>
              <button type="button" className="secondary" onClick={resetConversation}>
                Clear conversation
              </button>
            </div>

            {aiUnavailable ? (
              <p className="warning">AI provider unavailable. Responses may be limited to structured discharge-plan data.</p>
            ) : null}

            <div className="chat-log" aria-live="polite">
              {chatMessages.length === 0 ? (
                <div className="empty-state">
                  <p>Ask a question to get started.</p>
                  <div className="suggestions">
                    {suggestedQuestions.map((item) => (
                      <button key={item} type="button" className="secondary" onClick={() => void submitQuestion(item)}>
                        {item}
                      </button>
                    ))}
                  </div>
                </div>
              ) : (
                chatMessages.map((message) => (
                  <article key={message.id} className={`message ${message.role}`}>
                    <p className="role">{message.role === 'assistant' ? 'DischargeVoice Assistant' : 'You'}</p>
                    <p>{message.text}</p>
                    <p className="time">{new Date(message.timestamp).toLocaleString()}</p>
                  </article>
                ))
              )}

              {assistantLoading ? <p className="muted">Assistant is thinking...</p> : null}
              {assistantError ? <p className="error">{assistantError}</p> : null}
            </div>

            <form className="composer" onSubmit={handleSend}>
              <textarea
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder="Ask about medication timing, appointments, warning signs, or home care"
                rows={3}
              />
              <button type="submit" disabled={!canSend}>
                Send
              </button>
            </form>
          </section>
        </div>
      )}
    </main>
  )
}

export default App
