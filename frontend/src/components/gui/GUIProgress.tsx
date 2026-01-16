import { Loader2 } from 'lucide-react'
import { ProgressProps } from '../../types'

export function GUIProgress({ message, indeterminate, value }: ProgressProps) {
  return (
    <div className="gui-card bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
      <div className="flex items-center gap-4">
        {indeterminate ? (
          <Loader2 className="w-6 h-6 text-aware-400 animate-spin" />
        ) : (
          <div className="flex-1">
            <div className="h-2 bg-slate-700 rounded-full overflow-hidden">
              <div
                className="h-full bg-aware-500 rounded-full transition-all duration-300"
                style={{ width: `${value || 0}%` }}
              />
            </div>
          </div>
        )}
        {message && (
          <span className="text-slate-400 text-sm">{message}</span>
        )}
        {!indeterminate && value !== undefined && (
          <span className="text-aware-400 font-medium">{value}%</span>
        )}
      </div>
    </div>
  )
}
