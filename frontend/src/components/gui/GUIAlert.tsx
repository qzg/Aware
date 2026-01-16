import { AlertCircle, CheckCircle, Info, AlertTriangle } from 'lucide-react'
import { AlertProps } from '../../types'

export function GUIAlert({ variant, title, message }: AlertProps) {
  const config = {
    info: {
      icon: Info,
      bgColor: 'bg-blue-500/10',
      borderColor: 'border-blue-500/30',
      iconColor: 'text-blue-400',
      titleColor: 'text-blue-300',
    },
    success: {
      icon: CheckCircle,
      bgColor: 'bg-emerald-500/10',
      borderColor: 'border-emerald-500/30',
      iconColor: 'text-emerald-400',
      titleColor: 'text-emerald-300',
    },
    warning: {
      icon: AlertTriangle,
      bgColor: 'bg-amber-500/10',
      borderColor: 'border-amber-500/30',
      iconColor: 'text-amber-400',
      titleColor: 'text-amber-300',
    },
    error: {
      icon: AlertCircle,
      bgColor: 'bg-red-500/10',
      borderColor: 'border-red-500/30',
      iconColor: 'text-red-400',
      titleColor: 'text-red-300',
    },
  }

  const { icon: Icon, bgColor, borderColor, iconColor, titleColor } = config[variant]

  return (
    <div className={`${bgColor} ${borderColor} border rounded-2xl p-4 flex items-start gap-3`}>
      <Icon className={`w-5 h-5 ${iconColor} flex-shrink-0 mt-0.5`} />
      <div>
        {title && (
          <h4 className={`font-medium ${titleColor} mb-1`}>{title}</h4>
        )}
        <p className="text-slate-300 text-sm">{message}</p>
      </div>
    </div>
  )
}
