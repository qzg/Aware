import '@testing-library/jest-dom'
import { vi } from 'vitest'

// Mock ResizeObserver
global.ResizeObserver = vi.fn().mockImplementation(() => ({
  observe: vi.fn(),
  unobserve: vi.fn(),
  disconnect: vi.fn(),
}))

// Mock matchMedia
Object.defineProperty(window, 'matchMedia', {
  writable: true,
  value: vi.fn().mockImplementation((query: string) => ({
    matches: false,
    media: query,
    onchange: null,
    addListener: vi.fn(),
    removeListener: vi.fn(),
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
    dispatchEvent: vi.fn(),
  })),
})

// Mock LiveKit
vi.mock('@livekit/components-react', () => ({
  LiveKitRoom: ({ children }: { children: React.ReactNode }) => children,
  useRoomContext: vi.fn(() => ({
    state: 'connected',
    localParticipant: {
      isMicrophoneEnabled: true,
      setMicrophoneEnabled: vi.fn(),
    },
  })),
  useDataChannel: vi.fn(() => ({
    message: null,
    send: vi.fn(),
  })),
  useLocalParticipant: vi.fn(() => ({
    localParticipant: {
      isMicrophoneEnabled: true,
      setMicrophoneEnabled: vi.fn(),
    },
    microphoneTrack: null,
  })),
  useParticipants: vi.fn(() => []),
  useConnectionState: vi.fn(() => 'connected'),
  useTracks: vi.fn(() => []),
  AudioTrack: () => null,
}))

// Mock livekit-client
vi.mock('livekit-client', () => ({
  Room: vi.fn(),
  RoomEvent: {
    DataReceived: 'dataReceived',
    ParticipantConnected: 'participantConnected',
    ParticipantDisconnected: 'participantDisconnected',
  },
  Track: {
    Source: {
      Microphone: 'microphone',
    },
  },
  ConnectionState: {
    Connected: 'connected',
    Disconnected: 'disconnected',
  },
}))

// Mock recharts (causes issues in tests)
vi.mock('recharts', () => ({
  ResponsiveContainer: ({ children }: { children: React.ReactNode }) => children,
  LineChart: () => null,
  Line: () => null,
  BarChart: () => null,
  Bar: () => null,
  PieChart: () => null,
  Pie: () => null,
  AreaChart: () => null,
  Area: () => null,
  XAxis: () => null,
  YAxis: () => null,
  CartesianGrid: () => null,
  Tooltip: () => null,
  Legend: () => null,
  Cell: () => null,
}))
