'use client'

import { useThemeStore } from '@/stores/useThemeStore'
import { useAuthStore } from '@/stores/useAuthStore'
import { Button } from '@/components/ui/button'
import { Moon, Sun, LogOut } from 'lucide-react'

export default function AppHeader() {
  const { theme, toggleTheme } = useThemeStore()
  const { user, clearAuth } = useAuthStore()

  return (
    <header className="sticky top-0 z-40 flex h-14 items-center justify-between border-b border-border bg-background px-6">
      <span className="text-sm font-medium text-foreground">
        {user?.firstName ? `Hello, ${user.firstName}` : 'App'}
      </span>
      <div className="flex items-center gap-2">
        <Button variant="ghost" size="icon" onClick={toggleTheme} aria-label="Toggle theme">
          {theme === 'dark' ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
        </Button>
        <Button variant="ghost" size="icon" onClick={clearAuth} aria-label="Sign out">
          <LogOut className="h-4 w-4" />
        </Button>
      </div>
    </header>
  )
}
