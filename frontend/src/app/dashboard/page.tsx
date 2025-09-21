'use client';

import { useState } from 'react';
import { useAuth } from '@/contexts/auth-context';
import { DocumentUpload } from '@/components/dashboard/document-upload';
import { DocumentList } from '@/components/dashboard/document-list';
import { AnalysisResults } from '@/components/dashboard/analysis-results';
import { ChatInterface } from '@/components/dashboard/chat-interface';
import { LanguageSelector } from '@/components/ui/language-selector';
import { CompactLanguageSelector } from '@/components/ui/language-switcher';
import { Button } from '@/components/ui/button';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { FileText, Upload, MessageSquare, BarChart3, Settings } from 'lucide-react';
import { Document, DocumentAnalysis } from '@/types';

export default function DashboardPage() {
  const { user, logout } = useAuth();
  const [selectedDocument, setSelectedDocument] = useState<Document | null>(null);
  const [selectedAnalysis, setSelectedAnalysis] = useState<DocumentAnalysis | null>(null);
  const [activeTab, setActiveTab] = useState('upload');

  const handleDocumentSelect = (document: Document) => {
    setSelectedDocument(document);
    setActiveTab('analysis');
  };

  const handleAnalysisSelect = (analysis: DocumentAnalysis) => {
    setSelectedAnalysis(analysis);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 via-white to-green-50">
      {/* Header */}
      <header className="bg-white shadow-sm border-b border-orange-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-4">
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 bg-gradient-to-r from-saffron to-indian-green rounded-lg flex items-center justify-center">
                  <FileText className="w-5 h-5 text-white" />
                </div>
                <h1 className="text-xl font-bold text-gray-900">Yoronaur</h1>
              </div>
              <span className="text-sm text-gray-500">Legal Document Analysis</span>
            </div>
            
            <div className="flex items-center space-x-4">
              <CompactLanguageSelector />
              <div className="flex items-center space-x-2">
                <span className="text-sm text-gray-600">Welcome, {user?.name}</span>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={logout}
                  className="text-gray-600 hover:text-gray-900"
                >
                  Logout
                </Button>
              </div>
            </div>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Tabs value={activeTab} onValueChange={setActiveTab} className="space-y-6">
          <TabsList className="grid w-full grid-cols-4 lg:w-1/2">
            <TabsTrigger value="upload" className="flex items-center space-x-2">
              <Upload className="w-4 h-4" />
              <span>Upload</span>
            </TabsTrigger>
            <TabsTrigger value="documents" className="flex items-center space-x-2">
              <FileText className="w-4 h-4" />
              <span>Documents</span>
            </TabsTrigger>
            <TabsTrigger value="analysis" className="flex items-center space-x-2">
              <BarChart3 className="w-4 h-4" />
              <span>Analysis</span>
            </TabsTrigger>
            <TabsTrigger value="chat" className="flex items-center space-x-2">
              <MessageSquare className="w-4 h-4" />
              <span>Chat</span>
            </TabsTrigger>
          </TabsList>

          <TabsContent value="upload" className="space-y-6">
            <div>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Upload Legal Document</h2>
              <p className="text-gray-600 mb-6">
                Upload your legal documents for AI-powered analysis, risk assessment, and multilingual support.
              </p>
            </div>
            <DocumentUpload onUploadSuccess={handleDocumentSelect} />
          </TabsContent>

          <TabsContent value="documents" className="space-y-6">
            <div>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Your Documents</h2>
              <p className="text-gray-600 mb-6">
                Manage and review all your uploaded legal documents and their analysis results.
              </p>
            </div>
            <DocumentList onDocumentSelect={handleDocumentSelect} />
          </TabsContent>

          <TabsContent value="analysis" className="space-y-6">
            <div>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Document Analysis</h2>
              <p className="text-gray-600 mb-6">
                Detailed AI analysis results with risk assessment and legal insights.
              </p>
            </div>
            <AnalysisResults 
              document={selectedDocument}
              onAnalysisSelect={handleAnalysisSelect}
            />
          </TabsContent>

          <TabsContent value="chat" className="space-y-6">
            <div>
              <h2 className="text-2xl font-bold text-gray-900 mb-2">Legal Assistant Chat</h2>
              <p className="text-gray-600 mb-6">
                Ask questions about your documents and get instant legal insights.
              </p>
            </div>
            <ChatInterface 
              document={selectedDocument}
              analysis={selectedAnalysis}
            />
          </TabsContent>
        </Tabs>
      </main>
    </div>
  );
}