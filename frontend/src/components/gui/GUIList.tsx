import { ListProps } from '../../types'

export function GUIList({ title, items, variant = 'default' }: ListProps) {
  if (variant === 'cards') {
    return (
      <div className="space-y-3">
        {title && (
          <h3 className="text-lg font-semibold text-white mb-4">{title}</h3>
        )}
        {items.map((item, index) => (
          <div
            key={index}
            className="gui-card bg-slate-800/50 border border-slate-700 rounded-xl p-4"
          >
            <h4 className="font-medium text-white mb-1">{item.title}</h4>
            {item.subtitle && (
              <p className="text-xs text-slate-500 mb-2">{item.subtitle}</p>
            )}
            {item.content && (
              <p className="text-sm text-slate-400">{item.content}</p>
            )}
          </div>
        ))}
      </div>
    )
  }

  return (
    <div className="gui-card bg-slate-800/50 border border-slate-700 rounded-2xl p-6">
      {title && (
        <h3 className="text-lg font-semibold text-white mb-4">{title}</h3>
      )}
      <ul className="space-y-3">
        {items.map((item, index) => (
          <li key={index} className="flex items-start gap-3">
            <span className="w-2 h-2 mt-2 rounded-full bg-aware-500 flex-shrink-0" />
            <div>
              <span className="text-white font-medium">{item.title}</span>
              {item.subtitle && (
                <span className="text-slate-500 text-sm ml-2">
                  {item.subtitle}
                </span>
              )}
              {item.content && (
                <p className="text-slate-400 text-sm mt-1">{item.content}</p>
              )}
            </div>
          </li>
        ))}
      </ul>
    </div>
  )
}
