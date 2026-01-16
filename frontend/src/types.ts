// Session types
export interface SessionInfo {
  roomName: string
  taskId: string
  token: string
  livekitUrl: string
  userId: string
}

// GUI Component types
export type GUIComponentType =
  | 'text'
  | 'card'
  | 'chart'
  | 'table'
  | 'input'
  | 'button'
  | 'select'
  | 'progress'
  | 'alert'
  | 'list'

export interface GUIComponent {
  type: GUIComponentType
  id: string
  props: Record<string, unknown>
}

export interface GUIState {
  components: GUIComponent[]
  layout: 'stack' | 'grid' | 'split'
  theme: 'light' | 'dark'
}

// Chart data types
export interface ChartDataset {
  label: string
  data: number[]
  borderColor?: string
  backgroundColor?: string
  fill?: boolean
}

export interface ChartData {
  labels: string[]
  datasets: ChartDataset[]
}

// Card props
export interface CardProps {
  title?: string
  subtitle?: string
  content?: string
  value?: string
  change?: string
  trend?: 'up' | 'down' | 'neutral'
  variant?: 'default' | 'metric' | 'hero'
}

// Chart props
export interface ChartProps {
  chartType: 'line' | 'bar' | 'pie' | 'candlestick' | 'area'
  title?: string
  data: ChartData
  options?: Record<string, unknown>
}

// Table props
export interface TableProps {
  title?: string
  columns: string[]
  rows: string[][]
}

// List props
export interface ListItem {
  title: string
  subtitle?: string
  content?: string
}

export interface ListProps {
  title?: string
  items: ListItem[]
  variant?: 'default' | 'cards'
}

// Input props
export interface InputProps {
  inputType: 'text' | 'select' | 'multiselect' | 'date' | 'number'
  label: string
  options?: string[]
  placeholder?: string
  value?: string
}

// Alert props
export interface AlertProps {
  variant: 'info' | 'success' | 'warning' | 'error'
  title?: string
  message: string
}

// Progress props
export interface ProgressProps {
  message?: string
  indeterminate?: boolean
  value?: number
}

// Text props
export interface TextProps {
  content: string
  variant?: 'default' | 'title' | 'subtitle' | 'muted'
}

// Data channel message types
export interface GUIUpdateMessage {
  type: 'gui_update'
  state: GUIState
}

export interface AgentMessage {
  source: string
  target?: string
  payload: {
    type: string
    [key: string]: unknown
  }
}
