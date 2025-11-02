'use client'

import { useState, useEffect } from 'react'
import FileUpload from './FileUpload'
import DocumentList from './DocumentList'
import AnalysisPanel from './AnalysisPanel'
import AlertsPanel from './AlertsPanel'
import QueryPanel from './QueryPanel'
import StatsPanel from './StatsPanel'
import { useWebSocket } from '@/contexts/WebSocketContext'
import { getAlertStats } from '@/lib/api'
import { AlertCircle, CheckCircle, Clock, FileText } from 'lucide-react'

export default function Dashboard() {
  const [selectedDocument, setSelectedDocument] = useState<number | null>(null)
  const [refreshTrigger, setRefreshTrigger] = useState(0)
  const [alertStats, setAlertStats] = useState<any>(null)
  const { messages, isConnected } = useWebSocket()

  useEffect(() => {
    // Listen for WebSocket messages
    const recentMessages = messages.slice(-5)
    if (recentMessages.length > 0) {
      const lastMessage = recentMessages[recentMessages.length - 1]
      if (lastMessage.type === 'document_uploaded' || lastMessage.type === 'analysis_completed') {
        setRefreshTrigger((prev) => prev + 1)
      }
    }
  }, [messages])

  useEffect(() => {
    // Fetch alert stats periodically
    const fetchStats = async () => {
      try {
        const stats = await getAlertStats()
        setAlertStats(stats)
      } catch (error) {
        console.error('Error fetching stats:', error)
      }
    }

    fetchStats()
    const interval = setInterval(fetchStats, 10000) // Refresh every 10 seconds

    return () => clearInterval(interval)
  }, [])

  return (
    <div className="space-y-6">
      {/* Connection Status */}
      <div className={`p-3 rounded-lg ${isConnected ? 'bg-green-50 border border-green-200' : 'bg-yellow-50 border border-yellow-200'}`}>
        <div className="flex items-center space-x-2">
          {isConnected ? (
            <>
              <CheckCircle className="w-5 h-5 text-green-600" />
              <span className="text-sm text-green-800">Connected to real-time updates</span>
            </>
          ) : (
            <>
              <Clock className="w-5 h-5 text-yellow-600" />
              <span className="text-sm text-yellow-800">Connecting to real-time updates...</span>
            </>
          )}
        </div>
      </div>

      {/* Quick Stats */}
      {alertStats && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="bg-white p-4 rounded-lg shadow-sm border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">Total Alerts</p>
                <p className="text-2xl font-bold text-gray-900">{alertStats.total}</p>
              </div>
              <AlertCircle className="w-8 h-8 text-blue-500" />
            </div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow-sm border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">Critical</p>
                <p className="text-2xl font-bold text-red-600">{alertStats.by_severity.critical}</p>
              </div>
              <AlertCircle className="w-8 h-8 text-red-500" />
            </div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow-sm border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">High</p>
                <p className="text-2xl font-bold text-orange-600">{alertStats.by_severity.high}</p>
              </div>
              <AlertCircle className="w-8 h-8 text-orange-500" />
            </div>
          </div>
          <div className="bg-white p-4 rounded-lg shadow-sm border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">Resolved</p>
                <p className="text-2xl font-bold text-green-600">{alertStats.resolved}</p>
              </div>
              <CheckCircle className="w-8 h-8 text-green-500" />
            </div>
          </div>
        </div>
      )}

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column - Upload & Documents */}
        <div className="lg:col-span-1 space-y-6">
          <FileUpload onUploadSuccess={() => setRefreshTrigger((prev) => prev + 1)} />
          <DocumentList
            selectedDocument={selectedDocument}
            onSelectDocument={setSelectedDocument}
            refreshTrigger={refreshTrigger}
          />
        </div>

        {/* Middle Column - Analysis & Query */}
        <div className="lg:col-span-1 space-y-6">
          {selectedDocument && (
            <>
              <AnalysisPanel documentId={selectedDocument} />
              <QueryPanel documentId={selectedDocument} />
            </>
          )}
          {!selectedDocument && (
            <div className="bg-white p-8 rounded-lg shadow-sm border text-center">
              <FileText className="w-12 h-12 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-500">Select a document to view analysis</p>
            </div>
          )}
        </div>

        {/* Right Column - Alerts */}
        <div className="lg:col-span-1">
          <AlertsPanel
            documentId={selectedDocument}
            refreshTrigger={refreshTrigger}
          />
        </div>
      </div>
    </div>
  )
}

