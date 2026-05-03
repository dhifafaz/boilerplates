import * as LucideIcons from 'lucide-react'
import { type LucideProps } from 'lucide-react'

interface IconRendererProps extends LucideProps {
  name: string
}

export function IconRenderer({ name, ...props }: IconRendererProps) {
  const Icon = (LucideIcons as Record<string, React.ComponentType<LucideProps>>)[name]
  if (!Icon) return null
  return <Icon {...props} />
}
