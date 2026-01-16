import { useEffect, useState, useCallback } from 'react'
import { useRoomContext, useDataChannel, useParticipants } from '@livekit/components-react'
import { DataPacket_Kind } from 'livekit-client'
import { LogOut, Mic, MicOff, Users } from 'lucide-react'
import { SessionInfo, GUIState, GUIUpdateMessage } from '../types'
import { DynamicGUI } from './DynamicGUI'
import { VoiceVisualizer } from './VoiceVisualizer'

interface AwareRoomProps {
  session: SessionInfo
  onDisconnect: () => void
}

const initialGUIState: GUIState = {
  components: [],
  layout: 'stack',
  theme: 'dark',
}

export function AwareRoom({ session, onDisconnect }: AwareRoomProps) {
  const room = useRoomContext()
  const participants = useParticipants()
  const [guiState, setGuiState] = useState<GUIState>(initialGUIState)
  const [isMuted, setIsMuted] = useState(false)
  const [isAgentSpeaking, setIsAgentSpeaking] = useState(false)

  // Handle data channel messages
  const { message: dataMessage } = useDataChannel('gui_update')

  useEffect(() => {
    if (dataMessage) {
      try {
        const decoded = new TextDecoder().decode(dataMessage.payload)
        const message = JSON.parse(decoded) as GUIUpdateMessage

        if (message.type === 'gui_update' && message.state) {
          setGuiState(message.state)
        }
      } catch (error) {
        console.error('Failed to parse GUI update:', error)
      }
    }
  }, [dataMessage])

  // Track agent audio activity
  useEffect(() => {
    const agentParticipant = participants.find(p =>
      p.identity.startsWith('agent-voice')
    )

    if (agentParticipant) {
      const handleSpeakingChanged = (speaking: boolean) => {
        setIsAgentSpeaking(speaking)
      }

      // Check if agent has audio tracks
      const audioTrack = agentParticipant.audioTrackPublications.values().next().value
      if (audioTrack?.track) {
        // Would integrate with LiveKit's audio level detection
      }
    }
  }, [participants])

  // Toggle microphone
  const toggleMute = useCallback(async () => {
    const localParticipant = room.localParticipant
    if (localParticipant) {
      const audioTrack = localParticipant.audioTrackPublications.values().next().value
      if (audioTrack?.track) {
        if (isMuted) {
          await audioTrack.track.unmute()
        } else {
          await audioTrack.track.mute()
        }
        setIsMuted(!isMuted)
      }
    }
  }, [room, isMuted])

  // Send user input to agents
  const sendUserInput = useCallback(async (inputId: string, value: string) => {
    const message = JSON.stringify({
      type: 'user_input',
      input_id: inputId,
      value,
    })

    await room.localParticipant.publishData(
      new TextEncoder().encode(message),
      { reliable: true }
    )
  }, [room])

  const agentCount = participants.filter(p =>
    p.identity.startsWith('agent-')
  ).length

  return (
    <div className="min-h-screen flex flex-col">
      {/* Header */}
      <header className="bg-slate-800/50 border-b border-slate-700 px-6 py-4">
        <div className="flex items-center justify-between max-w-7xl mx-auto">
          <div className="flex items-center gap-4">
            <h1 className="text-xl font-semibold text-white">Aware</h1>
            <div className="flex items-center gap-2 text-sm text-slate-400">
              <Users className="w-4 h-4" />
              <span>{agentCount} agent{agentCount !== 1 ? 's' : ''} connected</span>
            </div>
          </div>

          <div className="flex items-center gap-4">
            {/* Session info */}
            <div className="text-sm text-slate-400">
              Session: <span className="text-aware-400">{session.taskId}</span>
            </div>

            {/* Mic toggle */}
            <button
              onClick={toggleMute}
              className={`p-3 rounded-xl transition-all ${
                isMuted
                  ? 'bg-red-500/20 text-red-400 hover:bg-red-500/30'
                  : 'bg-aware-500/20 text-aware-400 hover:bg-aware-500/30'
              }`}
              title={isMuted ? 'Unmute' : 'Mute'}
            >
              {isMuted ? <MicOff className="w-5 h-5" /> : <Mic className="w-5 h-5" />}
            </button>

            {/* Disconnect */}
            <button
              onClick={onDisconnect}
              className="p-3 rounded-xl bg-slate-700 text-slate-300 hover:bg-slate-600 transition-all"
              title="End session"
            >
              <LogOut className="w-5 h-5" />
            </button>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="flex-1 flex">
        {/* Voice visualizer sidebar */}
        <aside className="w-80 bg-slate-800/30 border-r border-slate-700 p-6 flex flex-col">
          <VoiceVisualizer
            isMuted={isMuted}
            isAgentSpeaking={isAgentSpeaking}
            userName={session.userId}
          />

          {/* Quick actions */}
          <div className="mt-auto pt-6 border-t border-slate-700">
            <h3 className="text-sm font-medium text-slate-400 mb-3">Try saying:</h3>
            <div className="space-y-2">
              {[
                "Analyze IBM stock trends",
                "Compare AAPL and GOOGL",
                "Show me the market news",
              ].map((suggestion, i) => (
                <div
                  key={i}
                  className="text-sm text-slate-500 py-2 px-3 bg-slate-800/50 rounded-lg"
                >
                  "{suggestion}"
                </div>
              ))}
            </div>
          </div>
        </aside>

        {/* Dynamic GUI area */}
        <div className="flex-1 p-6 overflow-auto">
          <DynamicGUI
            state={guiState}
            onUserInput={sendUserInput}
          />
        </div>
      </main>
    </div>
  )
}
