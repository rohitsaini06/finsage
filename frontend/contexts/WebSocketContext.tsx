'use client'

import { createContext, useContext, useEffect, useState, ReactNode } from 'react'

interface WebSocketMessage {
  type: string
  [key: string]: any
}

interface WebSocketContextType {
  messages: WebSocketMessage[]
  isConnected: boolean
  sendMessage: (message: string) => void
}

const WebSocketContext = createContext<WebSocketContextType | undefined>(undefined)

export function WebSocketProvider({ children }: { children: ReactNode }) {
  const [messages, setMessages] = useState<WebSocketMessage[]>([])
  const [isConnected, setIsConnected] = useState(false)
  const [ws, setWs] = useState<WebSocket | null>(null)

  useEffect(() => {
    const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'
    const wsUrl = API_URL.replace('http', 'ws') + '/ws'
    
    const websocket = new WebSocket(wsUrl)

    websocket.onopen = () => {
      setIsConnected(true)
      setWs(websocket)
    }

    websocket.onmessage = (event) => {
      try {
        const message = JSON.parse(event.data)
        setMessages((prev) => [...prev, message])
      } catch (e) {
        // Handle non-JSON messages
        setMessages((prev) => [...prev, { type: 'message', content: event.data }])
      }
    }

    websocket.onerror = (error) => {
      console.error('WebSocket error:', error)
    }

    websocket.onclose = () => {
      setIsConnected(false)
      setWs(null)
    }

    return () => {
      websocket.close()
    }
  }, [])

  const sendMessage = (message: string) => {
    if (ws && isConnected) {
      ws.send(message)
    }
  }

  return (
    <WebSocketContext.Provider value={{ messages, isConnected, sendMessage }}>
      {children}
    </WebSocketContext.Provider>
  )
}

export function useWebSocket() {
  const context = useContext(WebSocketContext)
  if (context === undefined) {
    throw new Error('useWebSocket must be used within a WebSocketProvider')
  }
  return context
}

