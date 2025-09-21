'use client';

import { useLanguage } from '@/contexts/language-context';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Globe, Check, Loader2 } from 'lucide-react';
import { useState } from 'react';

const indianLanguages = [
  { code: 'en', name: 'English', nativeName: 'English', flag: '🇺🇸', description: 'Default language' },
  { code: 'hi', name: 'Hindi', nativeName: 'हिन्दी', flag: '🇮🇳', description: 'Most widely spoken Indian language' },
  { code: 'ta', name: 'Tamil', nativeName: 'தமிழ்', flag: '🇮🇳', description: 'Tamil Nadu, Sri Lanka, Singapore' },
  { code: 'te', name: 'Telugu', nativeName: 'తెలుగు', flag: '🇮🇳', description: 'Andhra Pradesh, Telangana' },
  { code: 'bn', name: 'Bengali', nativeName: 'বাংলা', flag: '🇮🇳', description: 'West Bengal, Bangladesh' },
  { code: 'gu', name: 'Gujarati', nativeName: 'ગુજરાતી', flag: '🇮🇳', description: 'Gujarat state' },
  { code: 'kn', name: 'Kannada', nativeName: 'ಕನ್ನಡ', flag: '🇮🇳', description: 'Karnataka state' },
  { code: 'ml', name: 'Malayalam', nativeName: 'മലയാളം', flag: '🇮🇳', description: 'Kerala state' },
  { code: 'mr', name: 'Marathi', nativeName: 'मराठी', flag: '🇮🇳', description: 'Maharashtra state' },
  { code: 'pa', name: 'Punjabi', nativeName: 'ਪੰਜਾਬੀ', flag: '🇮🇳', description: 'Punjab state' },
  { code: 'or', name: 'Odia', nativeName: 'ଓଡ଼ିଆ', flag: '🇮🇳', description: 'Odisha state' },
  { code: 'as', name: 'Assamese', nativeName: 'অসমীয়া', flag: '🇮🇳', description: 'Assam state' },
];

interface LanguageSettingsProps {
  onClose?: () => void;
}

export function LanguageSettings({ onClose }: LanguageSettingsProps) {
  const { currentLanguage, changeLanguage, isTranslating } = useLanguage();
  const [isChanging, setIsChanging] = useState(false);

  const handleLanguageChange = async (languageCode: string) => {
    if (languageCode === currentLanguage) return;
    
    setIsChanging(true);
    try {
      await changeLanguage(languageCode);
      onClose?.();
    } catch (error) {
      console.error('Failed to change language:', error);
    } finally {
      setIsChanging(false);
    }
  };

  const currentLang = indianLanguages.find(lang => lang.code === currentLanguage) || indianLanguages[0];

  return (
    <Card className="w-full max-w-4xl mx-auto">
      <CardHeader>
        <CardTitle className="flex items-center space-x-2">
          <Globe className="w-5 h-5" />
          <span>Language Settings</span>
          {isTranslating && (
            <Badge variant="secondary" className="ml-2">
              <Loader2 className="w-3 h-3 mr-1 animate-spin" />
              Translating...
            </Badge>
          )}
        </CardTitle>
        <CardDescription>
          Choose your preferred language for the Yoronaur platform. Documents and analysis results will be translated to your selected language.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <div className="space-y-6">
          {/* Current Language */}
          <div className="p-4 bg-saffron/10 border border-saffron/20 rounded-lg">
            <h3 className="font-medium text-gray-900 mb-2">Current Language</h3>
            <div className="flex items-center space-x-3">
              <span className="text-2xl">{currentLang.flag}</span>
              <div>
                <div className="font-medium">{currentLang.name}</div>
                <div className="text-sm text-gray-600">{currentLang.nativeName}</div>
              </div>
            </div>
          </div>

          {/* Language Grid */}
          <div>
            <h3 className="font-medium text-gray-900 mb-4">Available Languages</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {indianLanguages.map((language) => (
                <Card 
                  key={language.code}
                  className={`cursor-pointer transition-all hover:shadow-md ${
                    currentLanguage === language.code 
                      ? 'ring-2 ring-saffron bg-saffron/5' 
                      : 'hover:ring-1 hover:ring-gray-300'
                  }`}
                  onClick={() => handleLanguageChange(language.code)}
                >
                  <CardContent className="p-4">
                    <div className="flex items-start justify-between">
                      <div className="flex items-center space-x-3 flex-1">
                        <span className="text-xl">{language.flag}</span>
                        <div className="flex-1 min-w-0">
                          <div className="flex items-center space-x-2">
                            <h4 className="font-medium text-gray-900 truncate">
                              {language.name}
                            </h4>
                            {currentLanguage === language.code && (
                              <Check className="w-4 h-4 text-saffron flex-shrink-0" />
                            )}
                          </div>
                          <div className="text-sm text-gray-600 truncate">
                            {language.nativeName}
                          </div>
                          <div className="text-xs text-gray-500 mt-1">
                            {language.description}
                          </div>
                        </div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))}
            </div>
          </div>

          {/* Translation Info */}
          <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
            <h3 className="font-medium text-gray-900 mb-2">How Translation Works</h3>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>• Document analysis results are automatically translated to your preferred language</li>
              <li>• Chat conversations with the legal assistant support your selected language</li>
              <li>• Interface elements and labels are translated in real-time</li>
              <li>• Original document text remains unchanged for legal accuracy</li>
              <li>• You can switch languages anytime without losing your data</li>
            </ul>
          </div>

          {/* Action Buttons */}
          <div className="flex items-center justify-between pt-4 border-t">
            <div className="text-sm text-gray-600">
              Translation powered by Google Cloud AI
            </div>
            {onClose && (
              <Button 
                onClick={onClose}
                disabled={isChanging}
                className="bg-gradient-to-r from-saffron to-indian-green hover:from-saffron/90 hover:to-indian-green/90"
              >
                {isChanging ? (
                  <>
                    <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                    Applying...
                  </>
                ) : (
                  'Done'
                )}
              </Button>
            )}
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

// Compact language selector for header/navbar
export function CompactLanguageSelector() {
  const { currentLanguage, changeLanguage, isTranslating } = useLanguage();
  const [isOpen, setIsOpen] = useState(false);
  
  const currentLang = indianLanguages.find(lang => lang.code === currentLanguage) || indianLanguages[0];

  const handleLanguageSelect = async (languageCode: string) => {
    if (languageCode !== currentLanguage) {
      await changeLanguage(languageCode);
    }
    setIsOpen(false);
  };

  return (
    <div className="relative">
      <Button
        variant="outline"
        size="sm"
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center space-x-2"
        disabled={isTranslating}
      >
        <Globe className="w-4 h-4" />
        <span>{currentLang.flag}</span>
        <span className="hidden sm:inline text-sm">{currentLang.name}</span>
        {isTranslating && (
          <Loader2 className="w-3 h-3 animate-spin" />
        )}
      </Button>

      {isOpen && (
        <div className="absolute right-0 top-full mt-1 w-64 bg-white border border-gray-200 rounded-lg shadow-lg z-50 max-h-96 overflow-y-auto">
          <div className="p-2">
            <div className="text-xs font-medium text-gray-500 mb-2 px-2">Select Language</div>
            {indianLanguages.map((language) => (
              <button
                key={language.code}
                onClick={() => handleLanguageSelect(language.code)}
                className={`w-full flex items-center space-x-3 px-2 py-2 text-sm rounded hover:bg-gray-50 ${
                  currentLanguage === language.code ? 'bg-saffron/10 text-saffron' : 'text-gray-700'
                }`}
              >
                <span>{language.flag}</span>
                <div className="flex-1 text-left">
                  <div className="font-medium">{language.name}</div>
                  <div className="text-xs text-gray-500">{language.nativeName}</div>
                </div>
                {currentLanguage === language.code && (
                  <Check className="w-4 h-4" />
                )}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Backdrop to close dropdown */}
      {isOpen && (
        <div 
          className="fixed inset-0 z-40" 
          onClick={() => setIsOpen(false)}
        />
      )}
    </div>
  );
}