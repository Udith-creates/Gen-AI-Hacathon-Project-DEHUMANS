import { z } from 'zod';

// Risk Assessment Types
export type RiskLevel = 'low' | 'medium' | 'high' | 'critical';

export const DocumentAnalysisSchema = z.object({
  id: z.string(),
  documentId: z.string(),
  riskScore: z.number().min(0).max(100),
  riskLevel: z.enum(['low', 'medium', 'high', 'critical']),
  confidence: z.number().min(0).max(1),
  overallRiskScore: z.number().min(0).max(100),
  plainLanguageSummary: z.string(),
  recommendations: z.array(z.string()),
  clauses: z.array(z.object({
    id: z.string(),
    text: z.string(),
    clauseType: z.string().optional(),
    riskScore: z.number().min(0).max(100),
    riskFactors: z.array(z.string()),
    plainLanguageExplanation: z.string(),
    recommendations: z.array(z.string()),
    positionInDocument: z.number(),
  })),
  createdAt: z.date(),
  updatedAt: z.date(),
});

export type DocumentAnalysis = z.infer<typeof DocumentAnalysisSchema>;

// Document Types
export const DocumentSchema = z.object({
  id: z.string(),
  userId: z.string(),
  originalFilename: z.string(),
  filePath: z.string(),
  fileSize: z.number(),
  mimeType: z.string(),
  language: z.string().default('en'),
  documentType: z.string().optional(),
  status: z.enum(['uploaded', 'processing', 'analyzed', 'error']),
  processingStartedAt: z.date().optional(),
  processingCompletedAt: z.date().optional(),
  createdAt: z.date(),
  updatedAt: z.date(),
});

export type Document = z.infer<typeof DocumentSchema>;

// User Types
export const UserSchema = z.object({
  id: z.string(),
  email: z.string().email(),
  name: z.string(),
  phone: z.string().optional(),
  preferredLanguage: z.string().default('en'),
  subscriptionTier: z.enum(['free', 'premium', 'enterprise']).default('free'),
  profilePicture: z.string().url().optional(),
  emailVerified: z.boolean().default(false),
  authProvider: z.enum(['email', 'google']).default('email'),
  googleId: z.string().optional(),
  createdAt: z.date(),
  updatedAt: z.date(),
  isActive: z.boolean().default(true),
});

export type User = z.infer<typeof UserSchema>;

// Authentication Types
export const AuthResultSchema = z.object({
  user: UserSchema,
  accessToken: z.string(),
  refreshToken: z.string(),
});

export type AuthResult = z.infer<typeof AuthResultSchema>;

// API Response Types
export const ApiResponseSchema = z.object({
  success: z.boolean(),
  data: z.any().optional(),
  error: z.object({
    message: z.string(),
    code: z.string().optional(),
    details: z.any().optional(),
  }).optional(),
});

export type ApiResponse<T = any> = {
  success: boolean;
  data?: T;
  error?: {
    message: string;
    code?: string;
    details?: any;
  };
};

// Voice Interface Types
export const VoiceCommandSchema = z.object({
  command: z.string(),
  action: z.string(),
  parameters: z.record(z.any()).optional(),
});

export type VoiceCommand = z.infer<typeof VoiceCommandSchema>;

// Translation Types
export const TranslationSchema = z.object({
  originalText: z.string(),
  translatedText: z.string(),
  sourceLanguage: z.string(),
  targetLanguage: z.string(),
  confidence: z.number().min(0).max(1),
});

export type Translation = z.infer<typeof TranslationSchema>;

// Session Types
export const UserSessionSchema = z.object({
  id: z.string(),
  userId: z.string(),
  documentId: z.string().optional(),
  sessionData: z.record(z.any()),
  messages: z.array(z.object({
    id: z.string(),
    role: z.enum(['user', 'assistant']),
    content: z.string(),
    timestamp: z.date(),
  })),
  startedAt: z.date(),
  lastActivity: z.date(),
});

export type UserSession = z.infer<typeof UserSessionSchema>;

// Language Support
export const SupportedLanguages = {
  en: 'English',
  hi: 'हिन्दी',
  ta: 'தமிழ்',
  bn: 'বাংলা',
  te: 'తెలుగు',
  mr: 'मराठी',
  gu: 'ગુજરાતી',
  kn: 'ಕನ್ನಡ',
  ml: 'മലയാളം',
  pa: 'ਪੰਜਾਬੀ',
  ur: 'اردو',
} as const;

export type SupportedLanguage = keyof typeof SupportedLanguages;

// Error Types
export class YoronaurError extends Error {
  constructor(
    message: string,
    public code?: string,
    public statusCode?: number,
    public details?: any
  ) {
    super(message);
    this.name = 'YoronaurError';
  }
}

// Risk Categories
export const RiskCategories = {
  financial: 'Financial Risk',
  legal: 'Legal Risk',
  operational: 'Operational Risk',
  compliance: 'Compliance Risk',
  reputation: 'Reputation Risk',
} as const;

export type RiskCategory = keyof typeof RiskCategories;
