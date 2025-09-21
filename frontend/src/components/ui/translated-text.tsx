'use client';

import { useEffect, useState } from 'react';
import { useLanguage } from '@/contexts/language-context';

interface TranslatedTextProps {
  text: string;
  className?: string;
  fallback?: string;
}

export function TranslatedText({ text, className, fallback }: TranslatedTextProps) {
  const { currentLanguage, translate } = useLanguage();
  const [translatedText, setTranslatedText] = useState(text);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    if (currentLanguage === 'en') {
      setTranslatedText(text);
      return;
    }

    const translateText = async () => {
      if (!text.trim()) return;
      
      setIsLoading(true);
      try {
        const translated = await translate(text);
        setTranslatedText(translated);
      } catch (error) {
        console.error('Translation failed:', error);
        setTranslatedText(fallback || text);
      } finally {
        setIsLoading(false);
      }
    };

    translateText();
  }, [text, currentLanguage, translate, fallback]);

  if (isLoading) {
    return (
      <span className={`${className} opacity-70`}>
        {text}
      </span>
    );
  }

  return (
    <span className={className} data-translate data-original={text}>
      {translatedText}
    </span>
  );
}

// Higher-order component for translating entire components
interface TranslationWrapperProps {
  children: React.ReactNode;
  enabled?: boolean;
}

export function TranslationWrapper({ children, enabled = true }: TranslationWrapperProps) {
  const { currentLanguage } = useLanguage();

  if (!enabled || currentLanguage === 'en') {
    return <>{children}</>;
  }

  return (
    <div data-translation-enabled="true">
      {children}
    </div>
  );
}

// Hook for manual translation in components
export function useTranslation() {
  const { translate, currentLanguage } = useLanguage();

  const t = async (text: string): Promise<string> => {
    if (currentLanguage === 'en' || !text.trim()) {
      return text;
    }
    
    try {
      return await translate(text);
    } catch (error) {
      console.error('Translation error:', error);
      return text;
    }
  };

  return { t, currentLanguage, isEnglish: currentLanguage === 'en' };
}