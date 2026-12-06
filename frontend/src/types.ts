export type Medication = {
  name: string
  strength?: string | null
  dose?: string | null
  route?: string | null
  frequency?: string | null
  timing?: string | null
  duration?: string | null
  instructions?: string | null
}

export type FollowUpAppointment = {
  provider: string
  facility?: string | null
  date?: string | null
  time?: string | null
  purpose?: string | null
}

export type WarningSign = {
  symptom: string
  action: string
  urgency?: string | null
}

export type HomeCareInstruction = {
  category: string
  instruction: string
}

export type DischargePlan = {
  patient_id: string
  patient_name: string
  discharge_date?: string | null
  facility?: string | null
  responsible_professional?: string | null
  clinical_condition?: string | null
  discharge_summary?: string | null
  medications: Medication[]
  follow_up_appointments: FollowUpAppointment[]
  warning_signs: WarningSign[]
  home_care_instructions: HomeCareInstruction[]
}

export type AssistantResponse = {
  assistant_name: string
  answer: string
  source: string
  provider: string
  provider_warning?: string | null
  conversation_id: string
  timestamp: string
}

export type ChatMessage = {
  id: string
  role: 'user' | 'assistant'
  text: string
  timestamp: string
  source?: string
}
