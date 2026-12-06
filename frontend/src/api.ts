import type { AssistantResponse, DischargePlan } from './types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://127.0.0.1:8000'

export async function fetchDischargePlan(token: string, patientId: string): Promise<DischargePlan> {
  const response = await fetch(`${API_BASE_URL}/api/discharge-plans/${encodeURIComponent(patientId)}`, {
    headers: {
      Authorization: ['Bearer', token].join(' '),
    },
  })

  if (!response.ok) {
    const errorText = await response.text()
    throw new Error(errorText || 'Failed to load discharge plan.')
  }

  return response.json()
}

export async function askAssistant(
  token: string,
  patientId: string,
  question: string,
  conversationId?: string,
): Promise<AssistantResponse> {
  const response = await fetch(`${API_BASE_URL}/api/assistant/ask`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: ['Bearer', token].join(' '),
    },
    body: JSON.stringify({
      patient_id: patientId,
      question,
      conversation_id: conversationId,
    }),
  })

  if (!response.ok) {
    const errorText = await response.text()
    throw new Error(errorText || 'Assistant request failed.')
  }

  return response.json()
}
