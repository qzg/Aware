import { useState, useCallback } from 'react'
import { LiveKitRoom } from '@livekit/components-react'
import { RoomConnector } from './components/RoomConnector'
import { AwareRoom } from './components/AwareRoom'
import { SessionInfo } from './types'

function App() {
  const [session, setSession] = useState<SessionInfo | null>(null)
  const [isConnecting, setIsConnecting] = useState(false)

  const handleConnect = useCallback(async (userId: string, taskDescription?: string) => {
    setIsConnecting(true)
    try {
      const response = await fetch('/api/sessions', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          user_id: userId,
          task_description: taskDescription,
        }),
      })

      if (!response.ok) {
        throw new Error('Failed to create session')
      }

      const data = await response.json()
      setSession({
        roomName: data.room_name,
        taskId: data.task_id,
        token: data.token,
        livekitUrl: data.livekit_url,
        userId,
      })
    } catch (error) {
      console.error('Connection error:', error)
      alert('Failed to connect. Make sure the backend is running.')
    } finally {
      setIsConnecting(false)
    }
  }, [])

  const handleDisconnect = useCallback(async () => {
    if (session) {
      try {
        await fetch(`/api/sessions/${session.roomName}`, {
          method: 'DELETE',
        })
      } catch (error) {
        console.error('Disconnect error:', error)
      }
    }
    setSession(null)
  }, [session])

  if (!session) {
    return (
      <RoomConnector
        onConnect={handleConnect}
        isConnecting={isConnecting}
      />
    )
  }

  return (
    <LiveKitRoom
      serverUrl={session.livekitUrl}
      token={session.token}
      connect={true}
      audio={true}
      video={false}
      onDisconnected={handleDisconnect}
    >
      <AwareRoom session={session} onDisconnect={handleDisconnect} />
    </LiveKitRoom>
  )
}

export default App
