'use client'

import { useState, useEffect } from 'react'
import { analyzeDocument, getAnalyses, Analysis } from '@/lib/api'
import { Brain, Loader2, AlertCircle } from 'lucide-react'

interface AnalysisPanelProps {
  documentId: number
}

export default function AnalysisPanel({ documentId }: AnalysisPanelProps) {
  const [analyses, setAnalyses] = useState<Analysis[]>([])
  const [analyzing, setAnalyzing] = useState(false)
  const [analysisType, setAnalysisType] = useState<'risk' | 'compliance' | 'summary'>('risk')

  useEffect(() => {
    fetchAnalyses()
  }, [documentId])

  const fetchAnalyses = async () => {
    try {
      const data = await getAnalyses(documentId)
      setAnalyses(data)
    } catch (error) {
      console.error('Error fetching analyses:', error)
    }
  }

  const handleAnalyze = async () => {
    setAnalyzing(true)
    try {
      await analyzeDocument(documentId, analysisType)
      // Refresh analyses
      setTimeout(() => fetchAnalyses(), 2000)
    } catch (error: any) {
      console.error('Analysis error:', error)
      alert(`Analysis failed: ${error.response?.data?.detail || error.message}`)
    } finally {
      setAnalyzing(false)
    }
  }

  const currentAnalysis = analyses.find(a => a.analysis_type === analysisType)

  return (
    <div className="bg-white rounded-lg shadow-sm border">
      <div className="p-4 border-b">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-semibold flex items-center">
            <Brain className="w-5 h-5 mr-2" />
            Analysis
          </h2>
        </div>
        
        <div className="mt-4 flex space-x-2">
          {(['risk', 'compliance', 'summary'] as const).map((type) => (
            <button
              key={type}
              onClick={() => setAnalysisType(type)}
              className={`px-3 py-1 rounded text-sm font-medium transition-colors ${
                analysisType === type
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              }`}
            >
              {type.charAt(0).toUpperCase() + type.slice(1)}
            </button>
          ))}
        </div>
      </div>

      <div className="p-4">
        <button
          onClick={handleAnalyze}
          disabled={analyzing}
          className="w-full px-4 py-2 bg-primary-600 text-white rounded-lg hover:bg-primary-700 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center"
        >
          {analyzing ? (
            <>
              <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              Analyzing...
            </>
          ) : (
            `Analyze ${analysisType.charAt(0).toUpperCase() + analysisType.slice(1)}`
          )}
        </button>

        {currentAnalysis && (
          <div className="mt-4 p-4 bg-gray-50 rounded-lg">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm font-medium">Confidence Score</span>
              <span className="text-sm font-bold text-primary-600">
                {(currentAnalysis.confidence_score * 100).toFixed(1)}%
              </span>
            </div>
            
            <div className="mt-4">
              <h3 className="font-semibold mb-2">Analysis Result:</h3>
              <div className="text-sm text-gray-700 whitespace-pre-wrap">
                {typeof currentAnalysis.metadata === 'object' && currentAnalysis.metadata ? (
                  <pre className="bg-white p-3 rounded border overflow-auto max-h-96">
                    {JSON.stringify(currentAnalysis.metadata, null, 2)}
                  </pre>
                ) : (
                  <p>{currentAnalysis.content}</p>
                )}
              </div>
            </div>
          </div>
        )}

        {!currentAnalysis && analyses.length === 0 && (
          <div className="mt-4 p-4 text-center text-gray-500">
            <AlertCircle className="w-8 h-8 mx-auto mb-2 text-gray-400" />
            <p>No analysis available. Click analyze to start.</p>
          </div>
        )}
      </div>
    </div>
  )
}

