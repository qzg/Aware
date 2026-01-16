import { TextProps } from '../../types'

export function GUIText({ content, variant = 'default' }: TextProps) {
  const styles = {
    default: 'text-slate-300',
    title: 'text-2xl font-bold text-white',
    subtitle: 'text-lg font-medium text-slate-400',
    muted: 'text-sm text-slate-500',
  }

  return <p className={styles[variant]}>{content}</p>
}
