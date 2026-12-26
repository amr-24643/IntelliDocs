export interface User {
  id: number
  name: string
  email: string
  created_at: string
}

export interface DocumentItem {
  id: number
  filename: string
  file_size: number
  page_count: number
  word_count: number
  processing_status: string
  created_at: string
}

export interface SourceReference {
  page: number
  excerpt: string
}

export interface ChatMessage {
  id: number
  role: 'user' | 'assistant'
  content: string
  source_references: SourceReference[]
  created_at: string
}

export interface Conversation {
  id: number
  title: string
  created_at: string
  messages: ChatMessage[]
}

export interface Summary {
  overview: string
  main_topic: string
  important_points: string[]
  key_findings: string[]
  conclusions: string[]
}

export interface ComparisonReport {
  overview: string
  similarities: string[]
  differences: string[]
  changed_information: string[]
  missing_or_additional: string[]
  important_changes: string[]
  conclusion: string
}
