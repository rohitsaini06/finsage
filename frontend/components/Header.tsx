'use client'

import { TrendingUp } from 'lucide-react'

export default function Header() {
  return (
    <header className="bg-white shadow-sm border-b">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <TrendingUp className="w-8 h-8 text-primary-600" />
            <div>
              <h1 className="text-2xl font-bold text-gray-900">FinSage</h1>
              <p className="text-sm text-gray-500">Real-Time Financial Due Diligence Copilot</p>
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}

