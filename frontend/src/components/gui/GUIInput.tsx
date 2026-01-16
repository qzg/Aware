import { useState } from 'react'
import { Send } from 'lucide-react'
import { InputProps } from '../../types'

interface GUIInputProps extends InputProps {
  onSubmit: (value: string) => void
}

export function GUIInput({
  inputType,
  label,
  options = [],
  placeholder,
  onSubmit,
}: GUIInputProps) {
  const [value, setValue] = useState('')

  const handleSubmit = () => {
    if (value.trim()) {
      onSubmit(value.trim())
      setValue('')
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSubmit()
    }
  }

  if (inputType === 'select' || inputType === 'multiselect') {
    return (
      <div className="gui-card bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
        <label className="block text-sm font-medium text-slate-300 mb-3">
          {label}
        </label>
        <select
          value={value}
          onChange={(e) => {
            setValue(e.target.value)
            onSubmit(e.target.value)
          }}
          className="w-full px-4 py-3 bg-slate-900/50 border border-slate-600 rounded-xl
                   text-white focus:outline-none focus:ring-2 focus:ring-aware-500
                   focus:border-transparent transition-all"
        >
          <option value="" disabled>
            Select an option...
          </option>
          {options.map((option, index) => (
            <option key={index} value={option}>
              {option}
            </option>
          ))}
        </select>
      </div>
    )
  }

  if (inputType === 'number') {
    return (
      <div className="gui-card bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
        <label className="block text-sm font-medium text-slate-300 mb-3">
          {label}
        </label>
        <div className="flex gap-2">
          <input
            type="number"
            value={value}
            onChange={(e) => setValue(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={placeholder}
            className="flex-1 px-4 py-3 bg-slate-900/50 border border-slate-600 rounded-xl
                     text-white placeholder-slate-500 focus:outline-none focus:ring-2
                     focus:ring-aware-500 focus:border-transparent transition-all"
          />
          <button
            onClick={handleSubmit}
            className="px-4 py-3 bg-aware-600 hover:bg-aware-500 text-white
                     rounded-xl transition-colors"
          >
            <Send className="w-5 h-5" />
          </button>
        </div>
      </div>
    )
  }

  if (inputType === 'date') {
    return (
      <div className="gui-card bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
        <label className="block text-sm font-medium text-slate-300 mb-3">
          {label}
        </label>
        <input
          type="date"
          value={value}
          onChange={(e) => {
            setValue(e.target.value)
            onSubmit(e.target.value)
          }}
          className="w-full px-4 py-3 bg-slate-900/50 border border-slate-600 rounded-xl
                   text-white focus:outline-none focus:ring-2 focus:ring-aware-500
                   focus:border-transparent transition-all"
        />
      </div>
    )
  }

  // Default text input
  return (
    <div className="gui-card bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
      <label className="block text-sm font-medium text-slate-300 mb-3">
        {label}
      </label>
      <div className="flex gap-2">
        <input
          type="text"
          value={value}
          onChange={(e) => setValue(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder={placeholder || 'Type here...'}
          className="flex-1 px-4 py-3 bg-slate-900/50 border border-slate-600 rounded-xl
                   text-white placeholder-slate-500 focus:outline-none focus:ring-2
                   focus:ring-aware-500 focus:border-transparent transition-all"
        />
        <button
          onClick={handleSubmit}
          className="px-4 py-3 bg-aware-600 hover:bg-aware-500 text-white
                   rounded-xl transition-colors"
        >
          <Send className="w-5 h-5" />
        </button>
      </div>
    </div>
  )
}
