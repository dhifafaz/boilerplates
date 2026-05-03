import type { Metadata } from 'next'

export const metadata: Metadata = { title: 'Users' }

export default function UsersPage() {
  return (
    <div>
      <h1 className="text-2xl font-semibold text-foreground">Users</h1>
      <p className="mt-2 text-muted-foreground">Manage system users.</p>
    </div>
  )
}
