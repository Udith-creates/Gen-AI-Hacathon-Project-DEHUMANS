// Re-export shared types
export * from '@yoronaur/shared/src/types'

// Frontend-specific types
export interface User {
  id: string
  email: string
  name: string
  phone?: string
  preferred_language: string
  subscription_tier: 'free' | 'premium' | 'enterprise'
  email_verified: boolean
  profile_picture?: string
  created_at: string
}

export interface Document {
  id: string
  original_filename: string
  file_size: number
  mime_type: string
  language: string
  document_type?: string
  status: 'uploaded' | 'processing' | 'analyzed' | 'error'
  error_message?: string
  page_count?: number
  word_count?: number
  created_at: string
  processing_started_at?: string
  processing_completed_at?: string
  has_analysis: boolean
  // Additional fields for compatibility
  filename: string // Alias for original_filename
  file_path: string
  updated_at: string
  user_id: string
  analysis_summary?: {
    risk_level: 'low' | 'medium' | 'high'
    summary: string
    key_points: string[]
  }
}

export interface DocumentAnalysis {
  id: string
  document_id: string
  overall_risk_score: number
  risk_level: 'low' | 'medium' | 'high' | 'critical'
  confidence_score: number
  plain_language_summary: string
  recommendations?: string
  processing_time_seconds?: number
  ai_model_version?: string
  created_at: string
  clauses: Clause[]
  // Additional fields for compatibility
  summary: string // Alias for plain_language_summary
  risk_assessment?: {
    overall_risk: 'low' | 'medium' | 'high' | 'critical'
    risk_score: number
    key_risks: string[]
    mitigation_strategies: string[]
  }
  key_clauses: Clause[] // Alias for clauses
  suggestions: string[]
  metadata?: {
    processing_time: number
    ai_model_version: string
    confidence_score: number
    page_count: number
    word_count: number
    entities?: any[]
    language_detected: string
  }
}

export interface Clause {
  id: string
  clause_text: string
  clause_type?: string
  risk_score: number
  risk_factors: string[]
  plain_language_explanation: string
  recommendations?: string
  position_in_document: number
  // Additional fields for compatibility
  content: string // Alias for clause_text
  risk_level: 'low' | 'medium' | 'high'
  analysis: string // Alias for plain_language_explanation
  suggestions?: string // Alias for recommendations
  page_number?: number
  confidence_score: number
}

export interface ChatSession {
  id: string
  document_id?: string
  messages: ChatMessage[]
  started_at: string
  last_activity: string
}

export interface ChatMessage {
  role: 'user' | 'assistant'
  content: string
  timestamp: string
  message_id?: string
  message: string // Alias for content for API compatibility
  document_id?: string
  metadata?: {
    sources?: string[]
    confidence?: number
    processing_time?: number
  }
  error?: boolean
}

export interface ApiResponse<T = any> {
  success: boolean
  data?: T
  error?: {
    message: string
    code: string
  }
}

export interface AuthTokens {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
}

export interface DocumentUploadResponse {
  id: string
  filename: string
  file_size: number
  status: string
  message: string
}

export interface UserStats {
  user_id: string
  email: string
  name: string
  subscription_tier: string
  documents_uploaded: number
  documents_analyzed: number
  account_created: string
  email_verified: boolean
}

// Language options for the platform
export interface Language {
  code: string
  name: string
  nativeName: string
  flag: string
}

export const SUPPORTED_LANGUAGES: Language[] = [
  { code: 'en', name: 'English', nativeName: 'English', flag: '🇺🇸' },
  { code: 'hi', name: 'Hindi', nativeName: 'हिन्दी', flag: '🇮🇳' },
  { code: 'ta', name: 'Tamil', nativeName: 'தமிழ்', flag: '🇮🇳' },
  { code: 'bn', name: 'Bengali', nativeName: 'বাংলা', flag: '🇮🇳' },
  { code: 'te', name: 'Telugu', nativeName: 'తెలుగు', flag: '🇮🇳' },
  { code: 'mr', name: 'Marathi', nativeName: 'मराठी', flag: '🇮🇳' },
  { code: 'gu', name: 'Gujarati', nativeName: 'ગુજરાતી', flag: '🇮🇳' },
  { code: 'kn', name: 'Kannada', nativeName: 'ಕನ್ನಡ', flag: '🇮🇳' },
  { code: 'ml', name: 'Malayalam', nativeName: 'മലയാളം', flag: '🇮🇳' },
  { code: 'pa', name: 'Punjabi', nativeName: 'ਪੰਜਾਬੀ', flag: '🇮🇳' },
]

// Risk level styling helpers
export const getRiskLevelColor = (level: string): string => {
  switch (level) {
    case 'low':
      return 'text-green-600 bg-green-50 border-green-200'
    case 'medium':
      return 'text-yellow-600 bg-yellow-50 border-yellow-200'
    case 'high':
      return 'text-orange-600 bg-orange-50 border-orange-200'
    case 'critical':
      return 'text-red-600 bg-red-50 border-red-200'
    default:
      return 'text-gray-600 bg-gray-50 border-gray-200'
  }
}

export const getRiskScoreColor = (score: number): string => {
  if (score < 25) return 'text-green-600'
  if (score < 50) return 'text-yellow-600'
  if (score < 75) return 'text-orange-600'
  return 'text-red-600'
}