export default function AppFooter() {
  return (
    <footer className="border-t border-border px-6 py-3 text-xs text-muted-foreground">
      © {new Date().getFullYear()} {process.env.NEXT_PUBLIC_APP_NAME || 'App'}. All rights reserved.
    </footer>
  )
}
