'use client'

import { useState } from 'react'
import { queryDocuments, QueryResponse } from '@/lib/api'
import { Search, Loader2, MessageSquare } from 'lucide-react'

interface QueryPanelProps {
  documentId: number
}

export default function QueryPanel({ documentId }: QueryPanelProps) {
  const [query, setQuery] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<QueryResponse | null>(null)
  const [error, setError] = useState<string | null>(null)

  const exampleQueries = [
    'What are the main financial risks?',
    'What is the total revenue?',
    'Are there any compliance issues?',
    'Summarize key financial metrics',
  ]

  const handleQuery = async () => {
    if (!query.trim()) return

    setLoading(true)
    setError(null)
    setResult(null)

    try {
      const response = await queryDocuments(query, [documentId])
      setResult(response)
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || 'Query failed')
    } finally {
      setLoading(false)
    }
  }

  const handleExampleClick = (example: string) => {
    setQuery(example)
  }

  return (
    <div className="bg-white rounded-lg shadow-sm border">
      <div className="p-4 border-b">
        <h2 className="text-lg font-semibold flex items-center">
          <MessageSquare className="w-5 h-5 mr-2" />
          Query Documents
        </h2>
      </div>

      <div className="p-4">
        <div className="space-y-4">
          <div>
            <div className="flex space-x-2">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                onKeyPress={(e) => e.key === 'Enter' && handleQuery()}
                placeholder="Ask a question about the document..."
                className="flex-1 px-4 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
                disabled={loading}
              />
              <button
                onClick={handleQuery}
                disabled={loading || !query.trim()}
                className="px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center"
              >
                {loading ? (
                  <Loader2 className="w-4 h-4 animate-spin" />
                ) : (
                  <Search className="w-4 h-4" />
                )}
              </button>
            </div>
          </div>

          <div>
            <p className="text-xs text-gray-500 mb-2">Example queries:</p>
            <div className="flex flex-wrap gap-2">
              {exampleQueries.map((example, idx) => (
                <button
                  key={idx}
                  onClick={() => handleExampleClick(example)}
                  className="text-xs px-2 py-1 bg-gray-100 text-gray-700 rounded hover:bg-gray-200 transition-colors"
                >
                  {example}
                </button>
              ))}
            </div>
          </div>

          {error && (
            <div className="p-3 bg-red-50 border border-red-200 rounded-lg text-red-800 text-sm">
              {error}
            </div>
          )}

          {result && (
            <div className="p-4 bg-gray-50 rounded-lg space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-sm font-medium">Answer</span>
                <span className="text-xs text-gray-600">
                  Confidence: {(result.confidence * 100).toFixed(1)}%
                </span>
              </div>
              
              <p className="text-sm text-gray-700 whitespace-pre-wrap">{result.answer}</p>

              {result.sources && result.sources.length > 0 && (
                <div className="mt-3 pt-3 border-t">
                  <p className="text-xs font-medium mb-1">Sources:</p>
                  <ul className="text-xs text-gray-600 space-y-1">
                    {result.sources.map((source, idx) => (
                      <li key={idx} className="flex items-start">
                        <span className="mr-2">•</span>
                        <span>{source}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {result.source_documents && result.source_documents.length > 0 && (
                <div className="mt-3 pt-3 border-t">
                  <p className="text-xs font-medium mb-1">Document Sources:</p>
                  <div className="flex flex-wrap gap-2">
                    {result.source_documents.map((doc) => (
                      <span
                        key={doc.id}
                        className="text-xs px-2 py-1 bg-blue-100 text-blue-800 rounded"
                      >
                        {doc.filename}
                      </span>
                    ))}
                  </div>
                </div>
              )}

              {result.reasoning && (
                <div className="mt-3 pt-3 border-t">
                  <p className="text-xs font-medium mb-1">Reasoning:</p>
                  <p className="text-xs text-gray-600">{result.reasoning}</p>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

