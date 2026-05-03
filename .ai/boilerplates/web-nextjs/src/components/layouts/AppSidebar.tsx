'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { getMenuItems } from '@/config/menu'
import { cn } from '@/utils/cn'

interface AppSidebarProps {
  isAdmin?: boolean
}

export default function AppSidebar({ isAdmin = false }: AppSidebarProps) {
  const pathname = usePathname()
  const items = getMenuItems(isAdmin)

  return (
    <aside className="w-60 shrink-0 border-r border-sidebar-border bg-sidebar">
      <div className="flex h-14 items-center px-6 border-b border-sidebar-border">
        <span className="font-semibold text-sidebar-foreground">App</span>
      </div>
      <nav className="p-3 space-y-1">
        {items.map((item) => (
          <Link
            key={item.path}
            href={item.path}
            className={cn(
              'flex items-center gap-3 rounded-md px-3 py-2 text-sm font-medium transition-colors',
              pathname === item.path || pathname.startsWith(item.path + '/')
                ? 'bg-sidebar-accent text-sidebar-accent-foreground'
                : 'text-sidebar-foreground hover:bg-sidebar-accent hover:text-sidebar-accent-foreground',
            )}
          >
            {item.label}
          </Link>
        ))}
      </nav>
    </aside>
  )
}
