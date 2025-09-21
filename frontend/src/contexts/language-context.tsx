'use client';

import React, { createContext, useContext, useState, useEffect, ReactNode } from 'react';
import { translateText } from '@/lib/api';

interface LanguageContextType {
  currentLanguage: string;
  changeLanguage: (languageCode: string) => void;
  isTranslating: boolean;
  translate: (text: string, targetLanguage?: string) => Promise<string>;
}

const LanguageContext = createContext<LanguageContextType | undefined>(undefined);

interface LanguageProviderProps {
  children: ReactNode;
}

export function LanguageProvider({ children }: LanguageProviderProps) {
  const [currentLanguage, setCurrentLanguage] = useState('en');
  const [isTranslating, setIsTranslating] = useState(false);

  useEffect(() => {
    // Load saved language from localStorage
    const savedLanguage = localStorage.getItem('yoronaur-language');
    if (savedLanguage) {
      setCurrentLanguage(savedLanguage);
    } else {
      // Detect browser language and set if supported
      const browserLang = navigator.language.split('-')[0];
      const supportedLanguages = ['en', 'hi', 'ta', 'te', 'bn', 'gu', 'kn', 'ml', 'mr', 'pa', 'or', 'as'];
      if (supportedLanguages.includes(browserLang)) {
        setCurrentLanguage(browserLang);
      }
    }
  }, []);

  const changeLanguage = (languageCode: string) => {
    setCurrentLanguage(languageCode);
    localStorage.setItem('yoronaur-language', languageCode);
    
    // Translate current page content if not English
    if (languageCode !== 'en') {
      translatePageContent(languageCode);
    }
  };

  const translate = async (text: string, targetLanguage?: string): Promise<string> => {
    const target = targetLanguage || currentLanguage;
    
    if (target === 'en' || !text.trim()) {
      return text;
    }

    try {
      setIsTranslating(true);
      const translatedText = await translateText(text, target);
      return translatedText;
    } catch (error) {
      console.error('Translation error:', error);
      return text; // Return original text if translation fails
    } finally {
      setIsTranslating(false);
    }
  };

  const translatePageContent = async (languageCode: string) => {
    if (languageCode === 'en') return;

    setIsTranslating(true);
    
    try {
      // Find all translatable elements
      const elements = document.querySelectorAll('[data-translate]');
      
      for (const element of Array.from(elements)) {
        const originalText = element.getAttribute('data-original') || element.textContent;
        if (originalText) {
          // Store original text if not already stored
          if (!element.getAttribute('data-original')) {
            element.setAttribute('data-original', originalText);
          }
          
          // Translate and update
          try {
            const translatedText = await translateText(originalText, languageCode);
            element.textContent = translatedText;
          } catch (error) {
            console.error('Failed to translate element:', error);
          }
        }
      }
    } catch (error) {
      console.error('Page translation error:', error);
    } finally {
      setIsTranslating(false);
    }
  };

  const value: LanguageContextType = {
    currentLanguage,
    changeLanguage,
    isTranslating,
    translate,
  };

  return (
    <LanguageContext.Provider value={value}>
      {children}
    </LanguageContext.Provider>
  );
}

export function useLanguage(): LanguageContextType {
  const context = useContext(LanguageContext);
  if (context === undefined) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
}

// Helper hook for translating text in components
export function useTranslation() {
  const { translate, currentLanguage } = useLanguage();

  const t = async (text: string, targetLanguage?: string): Promise<string> => {
    return translate(text, targetLanguage);
  };

  return { t, currentLanguage };
}