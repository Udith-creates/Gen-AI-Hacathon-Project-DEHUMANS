'use client';

import { useState, useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { Alert, AlertDescription } from '@/components/ui/alert';
import { Badge } from '@/components/ui/badge';
import { Upload, FileText, CheckCircle, AlertCircle, Loader2 } from 'lucide-react';
import { Document } from '@/types';
import { uploadDocument } from '@/lib/api';

interface DocumentUploadProps {
  onUploadSuccess?: (document: Document) => void;
}

interface UploadProgress {
  filename: string;
  progress: number;
  status: 'uploading' | 'processing' | 'completed' | 'error';
  error?: string;
}

export function DocumentUpload({ onUploadSuccess }: DocumentUploadProps) {
  const [uploads, setUploads] = useState<UploadProgress[]>([]);
  const [isDragActive, setIsDragActive] = useState(false);

  const onDrop = useCallback(async (acceptedFiles: File[]) => {
    const newUploads: UploadProgress[] = acceptedFiles.map(file => ({
      filename: file.name,
      progress: 0,
      status: 'uploading' as const,
    }));

    setUploads(prev => [...prev, ...newUploads]);

    // Process each file
    for (let i = 0; i < acceptedFiles.length; i++) {
      const file = acceptedFiles[i];
      const uploadIndex = uploads.length + i;

      try {
        // Update progress during upload
        setUploads(prev => 
          prev.map((upload, idx) => 
            idx === uploadIndex 
              ? { ...upload, progress: 50, status: 'processing' as const }
              : upload
          )
        );

        const document = await uploadDocument(file);

        // Complete upload
        setUploads(prev => 
          prev.map((upload, idx) => 
            idx === uploadIndex 
              ? { ...upload, progress: 100, status: 'completed' as const }
              : upload
          )
        );

        if (onUploadSuccess) {
          onUploadSuccess(document);
        }
      } catch (error) {
        setUploads(prev => 
          prev.map((upload, idx) => 
            idx === uploadIndex 
              ? { 
                  ...upload, 
                  status: 'error' as const, 
                  error: error instanceof Error ? error.message : 'Upload failed'
                }
              : upload
          )
        );
      }
    }
  }, [uploads.length, onUploadSuccess]);

  const { getRootProps, getInputProps, isDragActive: dropzoneActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/msword': ['.doc'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
    },
    maxSize: 10 * 1024 * 1024, // 10MB
    onDragEnter: () => setIsDragActive(true),
    onDragLeave: () => setIsDragActive(false),
  });

  const clearUploads = () => {
    setUploads([]);
  };

  return (
    <div className="space-y-6">
      {/* Upload Area */}
      <Card className="border-2 border-dashed border-gray-300 hover:border-saffron transition-colors">
        <CardContent className="p-8">
          <div
            {...getRootProps()}
            className={`text-center cursor-pointer transition-all ${
              dropzoneActive || isDragActive
                ? 'bg-saffron/10 border-saffron'
                : 'hover:bg-gray-50'
            }`}
          >
            <input {...getInputProps()} />
            <div className="space-y-4">
              <div className="mx-auto w-16 h-16 bg-gradient-to-r from-saffron to-indian-green rounded-full flex items-center justify-center">
                <Upload className="w-8 h-8 text-white" />
              </div>
              <div>
                <h3 className="text-lg font-semibold text-gray-900">
                  Drop your legal documents here
                </h3>
                <p className="text-gray-600 mt-2">
                  or <span className="text-saffron font-medium">browse</span> to upload
                </p>
              </div>
              <div className="flex flex-wrap justify-center gap-2">
                <Badge variant="secondary">PDF</Badge>
                <Badge variant="secondary">DOC</Badge>
                <Badge variant="secondary">DOCX</Badge>
                <Badge variant="secondary">TXT</Badge>
              </div>
              <p className="text-sm text-gray-500">
                Maximum file size: 10MB
              </p>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Upload Progress */}
      {uploads.length > 0 && (
        <Card>
          <CardHeader className="flex flex-row items-center justify-between">
            <div>
              <CardTitle>Upload Progress</CardTitle>
              <CardDescription>
                Uploading and processing your documents
              </CardDescription>
            </div>
            <Button variant="outline" size="sm" onClick={clearUploads}>
              Clear
            </Button>
          </CardHeader>
          <CardContent className="space-y-4">
            {uploads.map((upload, index) => (
              <div key={index} className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-2">
                    <FileText className="w-4 h-4 text-gray-500" />
                    <span className="text-sm font-medium truncate max-w-xs">
                      {upload.filename}
                    </span>
                  </div>
                  <div className="flex items-center space-x-2">
                    {upload.status === 'uploading' && (
                      <Loader2 className="w-4 h-4 animate-spin text-saffron" />
                    )}
                    {upload.status === 'processing' && (
                      <Loader2 className="w-4 h-4 animate-spin text-indian-green" />
                    )}
                    {upload.status === 'completed' && (
                      <CheckCircle className="w-4 h-4 text-green-500" />
                    )}
                    {upload.status === 'error' && (
                      <AlertCircle className="w-4 h-4 text-red-500" />
                    )}
                    <span className="text-xs text-gray-500">
                      {upload.status === 'uploading' && 'Uploading...'}
                      {upload.status === 'processing' && 'Processing...'}
                      {upload.status === 'completed' && 'Completed'}
                      {upload.status === 'error' && 'Failed'}
                    </span>
                  </div>
                </div>
                
                {upload.status !== 'error' && (
                  <Progress 
                    value={upload.progress} 
                    className="h-2"
                  />
                )}
                
                {upload.error && (
                  <Alert variant="destructive">
                    <AlertCircle className="h-4 w-4" />
                    <AlertDescription>
                      {upload.error}
                    </AlertDescription>
                  </Alert>
                )}
              </div>
            ))}
          </CardContent>
        </Card>
      )}

      {/* Upload Instructions */}
      <Card>
        <CardHeader>
          <CardTitle>Supported Document Types</CardTitle>
          <CardDescription>
            Yoronaur can analyze various types of legal documents
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-2">
              <h4 className="font-medium text-gray-900">Contracts & Agreements</h4>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Sale agreements</li>
                <li>• Rental agreements</li>
                <li>• Employment contracts</li>
                <li>• Service agreements</li>
              </ul>
            </div>
            <div className="space-y-2">
              <h4 className="font-medium text-gray-900">Legal Documents</h4>
              <ul className="text-sm text-gray-600 space-y-1">
                <li>• Property deeds</li>
                <li>• Insurance policies</li>
                <li>• Legal notices</li>
                <li>• Court documents</li>
              </ul>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}