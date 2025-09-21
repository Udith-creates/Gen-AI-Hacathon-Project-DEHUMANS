'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Progress } from '@/components/ui/progress';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { 
  FileText, 
  AlertTriangle, 
  CheckCircle, 
  Clock, 
  TrendingUp,
  Scale,
  Shield,
  Eye,
  Download,
  Share
} from 'lucide-react';
import { Document, DocumentAnalysis, Clause, RiskAssessment } from '@/types';
import { getDocumentAnalysis } from '@/lib/api';
import { formatDate } from '@/lib/utils';

interface AnalysisResultsProps {
  document: Document | null;
  onAnalysisSelect?: (analysis: DocumentAnalysis) => void;
}

const riskColors = {
  low: 'text-green-600 bg-green-50',
  medium: 'text-yellow-600 bg-yellow-50',
  high: 'text-red-600 bg-red-50',
};

const riskIcons = {
  low: CheckCircle,
  medium: AlertTriangle,
  high: AlertTriangle,
};

export function AnalysisResults({ document, onAnalysisSelect }: AnalysisResultsProps) {
  const [analysis, setAnalysis] = useState<DocumentAnalysis | null>(null);
  const [loading, setLoading] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');

  useEffect(() => {
    if (document?.id) {
      loadAnalysis(document.id);
    }
  }, [document]);

  const loadAnalysis = async (documentId: string) => {
    try {
      setLoading(true);
      const analysisData = await getDocumentAnalysis(documentId);
      setAnalysis(analysisData);
      onAnalysisSelect?.(analysisData);
    } catch (error) {
      console.error('Failed to load analysis:', error);
    } finally {
      setLoading(false);
    }
  };

  if (!document) {
    return (
      <Card>
        <CardContent className="p-8 text-center">
          <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Select a document to view analysis
          </h3>
          <p className="text-gray-600">
            Choose a document from your list to see detailed AI analysis results.
          </p>
        </CardContent>
      </Card>
    );
  }

  if (loading) {
    return (
      <div className="space-y-4">
        <Card className="animate-pulse">
          <CardContent className="p-6">
            <div className="space-y-4">
              <div className="h-6 bg-gray-200 rounded w-3/4"></div>
              <div className="h-4 bg-gray-200 rounded w-1/2"></div>
              <div className="space-y-2">
                <div className="h-3 bg-gray-200 rounded"></div>
                <div className="h-3 bg-gray-200 rounded w-5/6"></div>
                <div className="h-3 bg-gray-200 rounded w-4/6"></div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    );
  }

  if (!analysis) {
    return (
      <Card>
        <CardContent className="p-8 text-center">
          <Clock className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <h3 className="text-lg font-medium text-gray-900 mb-2">
            Analysis in progress
          </h3>
          <p className="text-gray-600">
            Your document is being processed. Analysis results will appear here once ready.
          </p>
          <Button 
            variant="outline" 
            className="mt-4"
            onClick={() => loadAnalysis(document.id)}
          >
            Refresh
          </Button>
        </CardContent>
      </Card>
    );
  }

  const RiskIcon = riskIcons[analysis.risk_assessment?.overall_risk as keyof typeof riskIcons] || AlertTriangle;

  return (
    <div className="space-y-6">
      {/* Document Header */}
      <Card>
        <CardHeader>
          <div className="flex items-start justify-between">
            <div className="space-y-2">
              <CardTitle className="flex items-center space-x-2">
                <FileText className="w-5 h-5" />
                <span>{document.filename}</span>
              </CardTitle>
              <CardDescription>
                Analyzed on {formatDate(analysis.created_at)}
              </CardDescription>
            </div>
            <div className="flex items-center space-x-2">
              <Button variant="outline" size="sm">
                <Download className="w-4 h-4 mr-2" />
                Export
              </Button>
              <Button variant="outline" size="sm">
                <Share className="w-4 h-4 mr-2" />
                Share
              </Button>
            </div>
          </div>
        </CardHeader>
      </Card>

      {/* Risk Overview */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Shield className="w-5 h-5" />
            <span>Risk Assessment</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className={`p-2 rounded-lg ${riskColors[analysis.risk_assessment?.overall_risk as keyof typeof riskColors]}`}>
                  <RiskIcon className="w-6 h-6" />
                </div>
                <div>
                  <h3 className="font-medium text-gray-900">
                    {analysis.risk_assessment?.overall_risk?.toUpperCase()} Risk Level
                  </h3>
                  <p className="text-sm text-gray-600">
                    Overall document risk assessment
                  </p>
                </div>
              </div>
              <Badge 
                variant="secondary"
                className={riskColors[analysis.risk_assessment?.overall_risk as keyof typeof riskColors]}
              >
                Risk Score: {analysis.risk_assessment?.risk_score || 0}/100
              </Badge>
            </div>

            {analysis.risk_assessment?.key_risks && analysis.risk_assessment.key_risks.length > 0 && (
              <div className="space-y-2">
                <h4 className="font-medium text-gray-900">Key Risk Factors</h4>
                <div className="space-y-2">
                  {analysis.risk_assessment.key_risks.slice(0, 3).map((risk, index) => (
                    <Alert key={index} variant="destructive" className="py-2">
                      <AlertTriangle className="h-4 w-4" />
                      <AlertDescription className="text-sm">
                        {risk}
                      </AlertDescription>
                    </Alert>
                  ))}
                </div>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Analysis Tabs */}
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="grid w-full grid-cols-4">
          <TabsTrigger value="overview">Overview</TabsTrigger>
          <TabsTrigger value="clauses">Key Clauses</TabsTrigger>
          <TabsTrigger value="risks">Risk Details</TabsTrigger>
          <TabsTrigger value="suggestions">Suggestions</TabsTrigger>
        </TabsList>

        <TabsContent value="overview" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Document Summary</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div>
                  <h4 className="font-medium text-gray-900 mb-2">Summary</h4>
                  <p className="text-gray-700 leading-relaxed">
                    {analysis.summary || 'No summary available.'}
                  </p>
                </div>

                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="text-center p-4 bg-gray-50 rounded-lg">
                    <div className="text-2xl font-bold text-gray-900">
                      {analysis.metadata?.page_count || 0}
                    </div>
                    <div className="text-sm text-gray-600">Pages</div>
                  </div>
                  <div className="text-center p-4 bg-gray-50 rounded-lg">
                    <div className="text-2xl font-bold text-gray-900">
                      {analysis.metadata?.word_count || 0}
                    </div>
                    <div className="text-sm text-gray-600">Words</div>
                  </div>
                  <div className="text-center p-4 bg-gray-50 rounded-lg">
                    <div className="text-2xl font-bold text-gray-900">
                      {analysis.key_clauses?.length || 0}
                    </div>
                    <div className="text-sm text-gray-600">Key Clauses</div>
                  </div>
                  <div className="text-center p-4 bg-gray-50 rounded-lg">
                    <div className="text-2xl font-bold text-gray-900">
                      {analysis.metadata?.entities?.length || 0}
                    </div>
                    <div className="text-sm text-gray-600">Entities</div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="clauses" className="space-y-4">
          {analysis.key_clauses && analysis.key_clauses.length > 0 ? (
            analysis.key_clauses.map((clause, index) => (
              <Card key={index}>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <CardTitle className="text-lg">{clause.clause_type}</CardTitle>
                    <Badge 
                      variant="secondary"
                      className={riskColors[clause.risk_level as keyof typeof riskColors]}
                    >
                      {clause.risk_level} risk
                    </Badge>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3">
                    <div>
                      <h4 className="font-medium text-gray-900 mb-1">Content</h4>
                      <p className="text-gray-700 text-sm leading-relaxed">
                        {clause.content}
                      </p>
                    </div>
                    {clause.analysis && (
                      <div>
                        <h4 className="font-medium text-gray-900 mb-1">Analysis</h4>
                        <p className="text-gray-600 text-sm">
                          {clause.analysis}
                        </p>
                      </div>
                    )}
                    {clause.suggestions && (
                      <div>
                        <h4 className="font-medium text-gray-900 mb-1">Suggestions</h4>
                        <p className="text-gray-600 text-sm">
                          {clause.suggestions}
                        </p>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>
            ))
          ) : (
            <Card>
              <CardContent className="p-8 text-center">
                <Scale className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                <h3 className="text-lg font-medium text-gray-900 mb-2">
                  No key clauses identified
                </h3>
                <p className="text-gray-600">
                  The analysis did not identify any significant clauses in this document.
                </p>
              </CardContent>
            </Card>
          )}
        </TabsContent>

        <TabsContent value="risks" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>Detailed Risk Analysis</CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-6">
                {analysis.risk_assessment?.key_risks && (
                  <div>
                    <h4 className="font-medium text-gray-900 mb-3">Identified Risks</h4>
                    <div className="space-y-3">
                      {analysis.risk_assessment.key_risks.map((risk, index) => (
                        <div key={index} className="flex items-start space-x-3 p-3 border rounded-lg">
                          <AlertTriangle className="w-5 h-5 text-red-500 mt-0.5 flex-shrink-0" />
                          <div>
                            <p className="text-gray-700">{risk}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {analysis.risk_assessment?.mitigation_strategies && (
                  <div>
                    <h4 className="font-medium text-gray-900 mb-3">Mitigation Strategies</h4>
                    <div className="space-y-3">
                      {analysis.risk_assessment.mitigation_strategies.map((strategy, index) => (
                        <div key={index} className="flex items-start space-x-3 p-3 bg-green-50 border border-green-200 rounded-lg">
                          <CheckCircle className="w-5 h-5 text-green-500 mt-0.5 flex-shrink-0" />
                          <div>
                            <p className="text-gray-700">{strategy}</p>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </TabsContent>

        <TabsContent value="suggestions" className="space-y-4">
          <Card>
            <CardHeader>
              <CardTitle>AI Recommendations</CardTitle>
              <CardDescription>
                Suggestions to improve your document and reduce risks
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                {analysis.suggestions && analysis.suggestions.length > 0 ? (
                  analysis.suggestions.map((suggestion, index) => (
                    <div key={index} className="p-4 border rounded-lg bg-blue-50 border-blue-200">
                      <div className="flex items-start space-x-3">
                        <TrendingUp className="w-5 h-5 text-blue-500 mt-0.5 flex-shrink-0" />
                        <div>
                          <p className="text-gray-700">{suggestion}</p>
                        </div>
                      </div>
                    </div>
                  ))
                ) : (
                  <div className="text-center py-8">
                    <Eye className="w-12 h-12 text-gray-400 mx-auto mb-4" />
                    <h3 className="text-lg font-medium text-gray-900 mb-2">
                      No suggestions available
                    </h3>
                    <p className="text-gray-600">
                      The analysis did not generate specific suggestions for this document.
                    </p>
                  </div>
                )}
              </div>
            </CardContent>
          </Card>
        </TabsContent>
      </Tabs>
    </div>
  );
}