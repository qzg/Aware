import { Mic, Volume2 } from 'lucide-react'

interface VoiceVisualizerProps {
  isMuted: boolean
  isAgentSpeaking: boolean
  userName: string
}

export function VoiceVisualizer({ isMuted, isAgentSpeaking, userName }: VoiceVisualizerProps) {
  return (
    <div className="space-y-6">
      {/* User status */}
      <div className="text-center">
        <div
          className={`w-24 h-24 mx-auto rounded-full flex items-center justify-center
                     transition-all duration-300 ${
                       isMuted
                         ? 'bg-slate-700'
                         : 'bg-gradient-to-br from-aware-500 to-indigo-600 voice-active'
                     }`}
        >
          <Mic className={`w-10 h-10 ${isMuted ? 'text-slate-500' : 'text-white'}`} />
        </div>
        <h3 className="mt-4 text-lg font-medium text-white">{userName}</h3>
        <p className={`text-sm ${isMuted ? 'text-red-400' : 'text-aware-400'}`}>
          {isMuted ? 'Microphone muted' : 'Listening...'}
        </p>
      </div>

      {/* Divider */}
      <div className="border-t border-slate-700" />

      {/* Agent status */}
      <div className="text-center">
        <div
          className={`w-20 h-20 mx-auto rounded-full flex items-center justify-center
                     transition-all duration-300 ${
                       isAgentSpeaking
                         ? 'bg-gradient-to-br from-emerald-500 to-teal-600 voice-active'
                         : 'bg-slate-700'
                     }`}
        >
          <Volume2 className={`w-8 h-8 ${isAgentSpeaking ? 'text-white' : 'text-slate-500'}`} />
        </div>
        <h3 className="mt-3 text-md font-medium text-white">AI Assistant</h3>
        <p className={`text-sm ${isAgentSpeaking ? 'text-emerald-400' : 'text-slate-500'}`}>
          {isAgentSpeaking ? 'Speaking...' : 'Ready'}
        </p>
      </div>

      {/* Audio levels visualization */}
      <div className="flex justify-center gap-1 h-16 items-end">
        {Array.from({ length: 12 }).map((_, i) => {
          const height = isAgentSpeaking || !isMuted
            ? Math.random() * 100
            : 10

          return (
            <div
              key={i}
              className={`w-2 rounded-full transition-all duration-75 ${
                isAgentSpeaking
                  ? 'bg-emerald-500'
                  : isMuted
                  ? 'bg-slate-600'
                  : 'bg-aware-500'
              }`}
              style={{ height: `${height}%` }}
            />
          )
        })}
      </div>
    </div>
  )
}
