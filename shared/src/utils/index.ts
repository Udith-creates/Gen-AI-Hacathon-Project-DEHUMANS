import type { RiskLevel, RiskCategory } from '../types';

// Risk Level Utils
export const getRiskColor = (level: RiskLevel): string => {
  switch (level) {
    case 'low':
      return '#10b981'; // green
    case 'medium':
      return '#f59e0b'; // amber
    case 'high':
      return '#f97316'; // orange
    case 'critical':
      return '#ef4444'; // red
    default:
      return '#6b7280'; // gray
  }
};

export const getRiskScore = (level: RiskLevel): number => {
  switch (level) {
    case 'low':
      return 25;
    case 'medium':
      return 50;
    case 'high':
      return 75;
    case 'critical':
      return 90;
    default:
      return 0;
  }
};

export const getRiskLevelFromScore = (score: number): RiskLevel => {
  if (score >= 80) return 'critical';
  if (score >= 60) return 'high';
  if (score >= 40) return 'medium';
  return 'low';
};

// Language Utils
export const getLanguageCode = (language: string): string => {
  const languageCodes: Record<string, string> = {
    en: 'en-US',
    hi: 'hi-IN',
    ta: 'ta-IN',
    bn: 'bn-IN',
    te: 'te-IN',
    mr: 'mr-IN',
    gu: 'gu-IN',
    kn: 'kn-IN',
    ml: 'ml-IN',
    pa: 'pa-IN',
    ur: 'ur-IN',
  };
  return languageCodes[language] || 'en-US';
};

export const isRTLLanguage = (language: string): boolean => {
  return language === 'ur'; // Urdu is RTL
};

// File Utils
export const formatFileSize = (bytes: number): string => {
  const sizes = ['B', 'KB', 'MB', 'GB'];
  if (bytes === 0) return '0 B';
  const i = Math.floor(Math.log(bytes) / Math.log(1024));
  return `${(bytes / Math.pow(1024, i)).toFixed(1)} ${sizes[i]}`;
};

export const isValidFileType = (mimeType: string): boolean => {
  const allowedTypes = [
    'application/pdf',
    'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
    'image/jpeg',
    'image/png',
  ];
  return allowedTypes.includes(mimeType);
};

// Date Utils
export const formatDate = (date: Date, locale = 'en-IN'): string => {
  return new Intl.DateTimeFormat(locale, {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
  }).format(date);
};

export const formatDateTime = (date: Date, locale = 'en-IN'): string => {
  return new Intl.DateTimeFormat(locale, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date);
};

export const timeAgo = (date: Date): string => {
  const now = new Date();
  const seconds = Math.floor((now.getTime() - date.getTime()) / 1000);

  const intervals = [
    { label: 'year', seconds: 31536000 },
    { label: 'month', seconds: 2592000 },
    { label: 'day', seconds: 86400 },
    { label: 'hour', seconds: 3600 },
    { label: 'minute', seconds: 60 },
  ];

  for (const interval of intervals) {
    const count = Math.floor(seconds / interval.seconds);
    if (count > 0) {
      return `${count} ${interval.label}${count !== 1 ? 's' : ''} ago`;
    }
  }

  return 'just now';
};

// Risk Analysis Utils
export const calculateOverallRisk = (clauses: Array<{ riskScore: number }>): number => {
  if (clauses.length === 0) return 0;
  
  const totalScore = clauses.reduce((sum, clause) => sum + clause.riskScore, 0);
  return Math.round(totalScore / clauses.length);
};

export const getRiskDistribution = (
  clauses: Array<{ riskScore: number }>
): Record<RiskLevel, number> => {
  const distribution = { low: 0, medium: 0, high: 0, critical: 0 };
  
  clauses.forEach(clause => {
    const level = getRiskLevelFromScore(clause.riskScore);
    distribution[level]++;
  });

  return distribution;
};

// Validation Utils
export const isValidEmail = (email: string): boolean => {
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  return emailRegex.test(email);
};

export const isValidPhone = (phone: string): boolean => {
  // Indian phone number validation
  const phoneRegex = /^[6-9]\d{9}$/;
  return phoneRegex.test(phone.replace(/\D/g, ''));
};

// Currency Utils
export const formatCurrency = (amount: number, currency = 'INR'): string => {
  return new Intl.NumberFormat('en-IN', {
    style: 'currency',
    currency,
  }).format(amount);
};

// Text Utils
export const truncateText = (text: string, maxLength: number): string => {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength) + '...';
};

export const capitalizeFirst = (text: string): string => {
  return text.charAt(0).toUpperCase() + text.slice(1);
};

// Constants
export const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB
export const SUPPORTED_FILE_TYPES = [
  'application/pdf',
  'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
  'image/jpeg',
  'image/png',
];

export const DEFAULT_PAGINATION = {
  page: 1,
  limit: 20,
};

export const RISK_THRESHOLDS = {
  low: 40,
  medium: 60,
  high: 80,
};

// API Response Helpers
export const createSuccessResponse = <T>(data: T) => ({
  success: true,
  data,
});

export const createErrorResponse = (message: string, code?: string, details?: any) => ({
  success: false,
  error: {
    message,
    code,
    details,
  },
});
