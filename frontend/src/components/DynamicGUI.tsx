import { GUIState, GUIComponent } from '../types'
import { GUICard } from './gui/GUICard'
import { GUIChart } from './gui/GUIChart'
import { GUITable } from './gui/GUITable'
import { GUIList } from './gui/GUIList'
import { GUIInput } from './gui/GUIInput'
import { GUIAlert } from './gui/GUIAlert'
import { GUIProgress } from './gui/GUIProgress'
import { GUIText } from './gui/GUIText'
import { Sparkles } from 'lucide-react'

interface DynamicGUIProps {
  state: GUIState
  onUserInput: (inputId: string, value: string) => void
}

export function DynamicGUI({ state, onUserInput }: DynamicGUIProps) {
  const { components, layout } = state

  // Show welcome state when no components
  if (components.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-full text-center">
        <div className="w-24 h-24 rounded-full bg-gradient-to-br from-aware-500/20 to-indigo-500/20 flex items-center justify-center mb-6">
          <Sparkles className="w-12 h-12 text-aware-400" />
        </div>
        <h2 className="text-2xl font-semibold text-white mb-2">
          Ready to assist
        </h2>
        <p className="text-slate-400 max-w-md">
          Start speaking to interact with the AI. The interface will update
          dynamically based on your conversation.
        </p>
      </div>
    )
  }

  const layoutClass = {
    stack: 'flex flex-col gap-4',
    grid: 'grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4',
    split: 'grid grid-cols-1 lg:grid-cols-2 gap-4',
  }[layout]

  return (
    <div className={layoutClass}>
      {components.map((component) => (
        <ComponentRenderer
          key={component.id}
          component={component}
          onUserInput={onUserInput}
        />
      ))}
    </div>
  )
}

interface ComponentRendererProps {
  component: GUIComponent
  onUserInput: (inputId: string, value: string) => void
}

function ComponentRenderer({ component, onUserInput }: ComponentRendererProps) {
  const { type, id, props } = component

  switch (type) {
    case 'text':
      return <GUIText {...(props as any)} />

    case 'card':
      return <GUICard {...(props as any)} />

    case 'chart':
      return <GUIChart {...(props as any)} />

    case 'table':
      return <GUITable {...(props as any)} />

    case 'list':
      return <GUIList {...(props as any)} />

    case 'input':
      return (
        <GUIInput
          {...(props as any)}
          onSubmit={(value) => onUserInput(id, value)}
        />
      )

    case 'button':
      return (
        <button
          onClick={() => onUserInput(id, 'clicked')}
          className="px-6 py-3 bg-aware-600 hover:bg-aware-500 text-white
                   font-medium rounded-xl transition-colors"
        >
          {(props as any).label || 'Button'}
        </button>
      )

    case 'select':
      return (
        <GUIInput
          inputType="select"
          label={(props as any).label || 'Select'}
          options={(props as any).options || []}
          onSubmit={(value) => onUserInput(id, value)}
        />
      )

    case 'progress':
      return <GUIProgress {...(props as any)} />

    case 'alert':
      return <GUIAlert {...(props as any)} />

    default:
      console.warn(`Unknown component type: ${type}`)
      return (
        <div className="p-4 bg-slate-800 rounded-xl text-slate-400">
          Unknown component: {type}
        </div>
      )
  }
}
