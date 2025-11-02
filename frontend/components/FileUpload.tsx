'use client'

import { useState } from 'react'
import { uploadFile } from '@/lib/api'
import { Upload, File, X } from 'lucide-react'

interface FileUploadProps {
  onUploadSuccess: () => void
}

export default function FileUpload({ onUploadSuccess }: FileUploadProps) {
  const [isDragging, setIsDragging] = useState(false)
  const [uploading, setUploading] = useState(false)
  const [uploadStatus, setUploadStatus] = useState<string | null>(null)

  const handleFileSelect = async (file: File) => {
    if (!file) return

    // Validate file type
    const allowedTypes = [
      'application/pdf',
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      'application/vnd.ms-excel',
      'text/csv'
    ]

    if (!allowedTypes.includes(file.type)) {
      setUploadStatus('error: Invalid file type. Please upload PDF, Excel, or CSV files.')
      return
    }

    setUploading(true)
    setUploadStatus('Uploading...')

    try {
      await uploadFile(file)
      setUploadStatus('success: File uploaded successfully!')
      onUploadSuccess()
      setTimeout(() => setUploadStatus(null), 3000)
    } catch (error: any) {
      setUploadStatus(`error: ${error.response?.data?.detail || error.message}`)
    } finally {
      setUploading(false)
    }
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(true)
  }

  const handleDragLeave = () => {
    setIsDragging(false)
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    setIsDragging(false)
    
    const file = e.dataTransfer.files[0]
    if (file) {
      handleFileSelect(file)
    }
  }

  const handleFileInput = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      handleFileSelect(file)
    }
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border p-6">
      <h2 className="text-lg font-semibold mb-4 flex items-center">
        <File className="w-5 h-5 mr-2" />
        Upload Document
      </h2>

      <div
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
        className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
          isDragging
            ? 'border-primary-500 bg-primary-50'
            : 'border-gray-300 hover:border-gray-400'
        } ${uploading ? 'opacity-50 pointer-events-none' : ''}`}
      >
        <Upload className="w-12 h-12 mx-auto mb-4 text-gray-400" />
        <p className="text-gray-600 mb-2">
          Drag and drop a file here, or click to select
        </p>
        <p className="text-sm text-gray-500 mb-4">
          Supported: PDF, Excel (.xlsx, .xls), CSV
        </p>
        <label className="cursor-pointer">
          <input
            type="file"
            accept=".pdf,.xlsx,.xls,.csv"
            onChange={handleFileInput}
            className="hidden"
            disabled={uploading}
          />
          <span className="inline-block px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 transition-colors">
            Select File
          </span>
        </label>
      </div>

      {uploadStatus && (
        <div
          className={`mt-4 p-3 rounded-lg ${
            uploadStatus.startsWith('error:')
              ? 'bg-red-50 text-red-800 border border-red-200'
              : 'bg-green-50 text-green-800 border border-green-200'
          }`}
        >
          <div className="flex items-center justify-between">
            <span className="text-sm">{uploadStatus.replace(/^(error:|success:)\s*/, '')}</span>
            <button
              onClick={() => setUploadStatus(null)}
              className="text-gray-500 hover:text-gray-700"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}

