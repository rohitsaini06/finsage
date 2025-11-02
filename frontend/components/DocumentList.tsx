'use client'

import { useState, useEffect } from 'react'
import { FileText, CheckCircle, Clock, XCircle } from 'lucide-react'
import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

interface Document {
  id: number
  filename: string
  file_type: string
  upload_date: string
  status: string
}

interface DocumentListProps {
  selectedDocument: number | null
  onSelectDocument: (id: number) => void
  refreshTrigger: number
}

export default function DocumentList({
  selectedDocument,
  onSelectDocument,
  refreshTrigger,
}: DocumentListProps) {
  const [documents, setDocuments] = useState<Document[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDocuments()
  }, [refreshTrigger])

  const fetchDocuments = async () => {
    try {
      const response = await axios.get(`${API_URL}/api/documents`)
      setDocuments(response.data.documents || [])
    } catch (error) {
      console.error('Error fetching documents:', error)
      setDocuments([])
    } finally {
      setLoading(false)
    }
  }

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-4 h-4 text-green-500" />
      case 'processing':
        return <Clock className="w-4 h-4 text-yellow-500 animate-spin" />
      case 'failed':
        return <XCircle className="w-4 h-4 text-red-500" />
      default:
        return <Clock className="w-4 h-4 text-gray-400" />
    }
  }

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border">
      <div className="p-4 border-b">
        <h2 className="text-lg font-semibold flex items-center">
          <FileText className="w-5 h-5 mr-2" />
          Documents
        </h2>
      </div>
      
      <div className="divide-y">
        {loading ? (
          <div className="p-8 text-center text-gray-500">Loading documents...</div>
        ) : documents.length === 0 ? (
          <div className="p-8 text-center text-gray-500">
            No documents uploaded yet
          </div>
        ) : (
          documents.map((doc) => (
            <button
              key={doc.id}
              onClick={() => onSelectDocument(doc.id)}
              className={`w-full p-4 text-left hover:bg-gray-50 transition-colors ${
                selectedDocument === doc.id ? 'bg-primary-50 border-l-4 border-primary-600' : ''
              }`}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1 min-w-0">
                  <p className="font-medium text-gray-900 truncate">{doc.filename}</p>
                  <p className="text-sm text-gray-500 mt-1">
                    {formatDate(doc.upload_date)}
                  </p>
                  <div className="flex items-center space-x-2 mt-2">
                    {getStatusIcon(doc.status)}
                    <span className="text-xs text-gray-500 capitalize">{doc.status}</span>
                  </div>
                </div>
              </div>
            </button>
          ))
        )}
      </div>
    </div>
  )
}

