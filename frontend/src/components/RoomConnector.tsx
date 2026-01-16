import { useState } from 'react'
import { Mic, Loader2, Sparkles } from 'lucide-react'

interface RoomConnectorProps {
  onConnect: (userId: string, taskDescription?: string) => void
  isConnecting: boolean
}

export function RoomConnector({ onConnect, isConnecting }: RoomConnectorProps) {
  const [userId, setUserId] = useState('')
  const [taskDescription, setTaskDescription] = useState('')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (userId.trim()) {
      onConnect(userId.trim(), taskDescription.trim() || undefined)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center p-4">
      <div className="max-w-md w-full">
        {/* Logo and title */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-20 h-20 rounded-full bg-gradient-to-br from-aware-500 to-indigo-600 mb-4">
            <Sparkles className="w-10 h-10 text-white" />
          </div>
          <h1 className="text-4xl font-bold bg-gradient-to-r from-aware-400 to-indigo-400 bg-clip-text text-transparent">
            Aware
          </h1>
          <p className="text-slate-400 mt-2">Voice-First AI Interface</p>
        </div>

        {/* Connection form */}
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="bg-slate-800/50 rounded-2xl p-6 backdrop-blur-sm border border-slate-700">
            <div className="space-y-4">
              <div>
                <label htmlFor="userId" className="block text-sm font-medium text-slate-300 mb-2">
                  Your Name or ID
                </label>
                <input
                  id="userId"
                  type="text"
                  value={userId}
                  onChange={(e) => setUserId(e.target.value)}
                  placeholder="Enter your name..."
                  className="w-full px-4 py-3 bg-slate-900/50 border border-slate-600 rounded-xl
                           text-white placeholder-slate-500 focus:outline-none focus:ring-2
                           focus:ring-aware-500 focus:border-transparent transition-all"
                  disabled={isConnecting}
                />
              </div>

              <div>
                <label htmlFor="task" className="block text-sm font-medium text-slate-300 mb-2">
                  What would you like to do? (optional)
                </label>
                <textarea
                  id="task"
                  value={taskDescription}
                  onChange={(e) => setTaskDescription(e.target.value)}
                  placeholder="e.g., Analyze IBM stock trends..."
                  rows={3}
                  className="w-full px-4 py-3 bg-slate-900/50 border border-slate-600 rounded-xl
                           text-white placeholder-slate-500 focus:outline-none focus:ring-2
                           focus:ring-aware-500 focus:border-transparent transition-all resize-none"
                  disabled={isConnecting}
                />
              </div>
            </div>
          </div>

          <button
            type="submit"
            disabled={!userId.trim() || isConnecting}
            className="w-full py-4 px-6 bg-gradient-to-r from-aware-600 to-indigo-600
                     hover:from-aware-500 hover:to-indigo-500 disabled:from-slate-600
                     disabled:to-slate-600 text-white font-semibold rounded-xl
                     transition-all duration-200 flex items-center justify-center gap-3
                     disabled:cursor-not-allowed shadow-lg shadow-aware-500/20"
          >
            {isConnecting ? (
              <>
                <Loader2 className="w-5 h-5 animate-spin" />
                Connecting...
              </>
            ) : (
              <>
                <Mic className="w-5 h-5" />
                Start Session
              </>
            )}
          </button>
        </form>

        {/* Info text */}
        <p className="text-center text-slate-500 text-sm mt-6">
          Speak naturally to interact with the AI assistant.
          <br />
          Your preferences and context are remembered.
        </p>
      </div>
    </div>
  )
}
