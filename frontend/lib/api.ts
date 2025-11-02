import axios from 'axios'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
})

export interface Document {
  id: number
  filename: string
  file_path: string
  file_type: string
  upload_date: string
  status: string
  metadata?: any
}

export interface Analysis {
  id: number
  document_id: number
  analysis_type: string
  content: string
  confidence_score: number
  created_at: string
  metadata?: any
}

export interface Alert {
  id: number
  document_id: number
  type: string
  severity: string
  message: string
  confidence: number
  created_at: string
  resolved: boolean
}

export interface QueryResponse {
  answer: string
  sources: string[]
  confidence: number
  reasoning: string
  source_documents?: Array<{ id: number; filename: string }>
}

export const uploadFile = async (file: File): Promise<Document> => {
  const formData = new FormData()
  formData.append('file', file)
  
  const response = await api.post('/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  })
  
  return response.data
}

export const analyzeDocument = async (
  documentId: number,
  analysisType: string = 'risk'
): Promise<any> => {
  const response = await api.post('/analyze', {
    document_id: documentId,
    analysis_type: analysisType,
  })
  
  return response.data
}

export const queryDocuments = async (
  query: string,
  documentIds?: number[]
): Promise<QueryResponse> => {
  const response = await api.post('/query', {
    query,
    document_ids: documentIds,
  })
  
  return response.data
}

export const getAnalyses = async (documentId: number): Promise<Analysis[]> => {
  const response = await api.get(`/analyze/${documentId}`)
  return response.data.analyses
}

export const getAlerts = async (
  documentId?: number,
  severity?: string
): Promise<Alert[]> => {
  const params: any = {}
  if (documentId) params.document_id = documentId
  if (severity) params.severity = severity
  
  const response = await api.get('/alerts', { params })
  return response.data.alerts
}

export const getAlertStats = async (): Promise<any> => {
  const response = await api.get('/alerts/stats')
  return response.data
}

export const resolveAlert = async (alertId: number): Promise<void> => {
  await api.patch(`/alerts/${alertId}/resolve`)
}

export const generateAlerts = async (documentId: number): Promise<void> => {
  await api.post('/alerts/generate', {
    document_id: documentId,
  })
}

