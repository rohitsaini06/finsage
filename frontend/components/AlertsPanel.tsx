'use client'

import { useState, useEffect } from 'react'
import { getAlerts, resolveAlert, Alert } from '@/lib/api'
import { AlertCircle, X, CheckCircle } from 'lucide-react'

interface AlertsPanelProps {
  documentId?: number | null
  refreshTrigger: number
}

export default function AlertsPanel({ documentId, refreshTrigger }: AlertsPanelProps) {
  const [alerts, setAlerts] = useState<Alert[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchAlerts()
  }, [documentId, refreshTrigger])

  const fetchAlerts = async () => {
    setLoading(true)
    try {
      const data = await getAlerts(documentId || undefined)
      setAlerts(data)
    } catch (error) {
      console.error('Error fetching alerts:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleResolve = async (alertId: number) => {
    try {
      await resolveAlert(alertId)
      fetchAlerts()
    } catch (error) {
      console.error('Error resolving alert:', error)
    }
  }

  const getSeverityColor = (severity: string) => {
    switch (severity.toLowerCase()) {
      case 'critical':
        return 'bg-red-100 border-red-300 text-red-800'
      case 'high':
        return 'bg-orange-100 border-orange-300 text-orange-800'
      case 'medium':
        return 'bg-yellow-100 border-yellow-300 text-yellow-800'
      case 'low':
        return 'bg-blue-100 border-blue-300 text-blue-800'
      default:
        return 'bg-gray-100 border-gray-300 text-gray-800'
    }
  }

  const filteredAlerts = alerts.filter(a => !a.resolved).slice(0, 10)

  return (
    <div className="bg-white rounded-lg shadow-sm border">
      <div className="p-4 border-b">
        <h2 className="text-lg font-semibold flex items-center">
          <AlertCircle className="w-5 h-5 mr-2" />
          Alerts
          {filteredAlerts.length > 0 && (
            <span className="ml-2 px-2 py-1 bg-red-100 text-red-800 text-xs font-bold rounded-full">
              {filteredAlerts.length}
            </span>
          )}
        </h2>
      </div>

      <div className="divide-y max-h-96 overflow-y-auto">
        {loading ? (
          <div className="p-8 text-center text-gray-500">Loading alerts...</div>
        ) : filteredAlerts.length === 0 ? (
          <div className="p-8 text-center text-gray-500">
            <CheckCircle className="w-8 h-8 mx-auto mb-2 text-green-500" />
            <p>No active alerts</p>
          </div>
        ) : (
          filteredAlerts.map((alert) => (
            <div
              key={alert.id}
              className={`p-4 border-l-4 ${getSeverityColor(alert.severity)}`}
            >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="flex items-center space-x-2 mb-1">
                    <span className="text-xs font-bold uppercase">{alert.severity}</span>
                    <span className="text-xs text-gray-600">
                      {(alert.confidence * 100).toFixed(0)}% confidence
                    </span>
                  </div>
                  <p className="text-sm font-medium mb-1">{alert.message}</p>
                  <p className="text-xs text-gray-600">
                    {new Date(alert.created_at).toLocaleString()}
                  </p>
                </div>
                <button
                  onClick={() => handleResolve(alert.id)}
                  className="ml-2 text-gray-400 hover:text-gray-600"
                  title="Resolve alert"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  )
}

