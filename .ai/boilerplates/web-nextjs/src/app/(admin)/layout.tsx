import AppHeader from '@/components/layouts/AppHeader'
import AppSidebar from '@/components/layouts/AppSidebar'
import AppFooter from '@/components/layouts/AppFooter'

export default function AdminLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="flex min-h-screen">
      <AppSidebar isAdmin />
      <div className="flex flex-1 flex-col">
        <AppHeader />
        <main className="flex-1 p-6">{children}</main>
        <AppFooter />
      </div>
    </div>
  )
}
