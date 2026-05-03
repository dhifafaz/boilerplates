import type { Metadata } from 'next'
import { AppProviders } from '@/components/providers/AppProviders'
import './globals.css'

export const metadata: Metadata = {
  title: {
    default: process.env.NEXT_PUBLIC_APP_NAME || 'App',
    template: `%s | ${process.env.NEXT_PUBLIC_APP_NAME || 'App'}`,
  },
  description: 'Built with Next.js + shadcn/ui + Tailwind v4',
  referrer: 'no-referrer',
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body>
        <AppProviders>{children}</AppProviders>
      </body>
    </html>
  )
}
