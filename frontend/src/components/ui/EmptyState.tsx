import type { LucideIcon } from 'lucide-react'

interface Props {
  icon: LucideIcon
  title: string
  description: string
}

export function EmptyState({ icon: Icon, title, description }: Props) {
  return (
    <div className="empty-state">
      <div className="empty-icon"><Icon size={24} aria-hidden="true" /></div>
      <strong>{title}</strong>
      <p>{description}</p>
    </div>
  )
}
