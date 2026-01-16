import { TrendingUp, TrendingDown, Minus } from 'lucide-react'
import { CardProps } from '../../types'

export function GUICard({
  title,
  subtitle,
  content,
  value,
  change,
  trend,
  variant = 'default',
}: CardProps) {
  const trendIcon = {
    up: <TrendingUp className="w-5 h-5 text-emerald-400" />,
    down: <TrendingDown className="w-5 h-5 text-red-400" />,
    neutral: <Minus className="w-5 h-5 text-slate-400" />,
  }

  const trendColor = {
    up: 'text-emerald-400',
    down: 'text-red-400',
    neutral: 'text-slate-400',
  }

  if (variant === 'hero') {
    return (
      <div className="gui-card col-span-full bg-gradient-to-br from-aware-600/20 to-indigo-600/20 border border-aware-500/30 rounded-2xl p-8">
        <h2 className="text-3xl font-bold text-white mb-2">{title}</h2>
        {subtitle && <p className="text-aware-300 text-lg mb-4">{subtitle}</p>}
        {content && <p className="text-slate-300">{content}</p>}
      </div>
    )
  }

  if (variant === 'metric') {
    return (
      <div className="gui-card bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
        <div className="flex items-start justify-between mb-2">
          <span className="text-slate-400 text-sm font-medium">{title}</span>
          {trend && trendIcon[trend]}
        </div>
        <div className="text-3xl font-bold text-white mb-1">{value}</div>
        {change && (
          <div className={`text-sm font-medium ${trend ? trendColor[trend] : 'text-slate-400'}`}>
            {change}
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="gui-card bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
      {title && <h3 className="text-lg font-semibold text-white mb-1">{title}</h3>}
      {subtitle && <p className="text-slate-400 text-sm mb-3">{subtitle}</p>}
      {content && <p className="text-slate-300">{content}</p>}
      {value && <div className="text-2xl font-bold text-white mt-2">{value}</div>}
    </div>
  )
}
