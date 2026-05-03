import { lazy } from 'react'
import { RouteObject } from 'react-router-dom'
import AuthGuard from './guards/AuthGuard'
import AppLayout from '@/components/layouts/AppLayout'

const Dashboard = lazy(() => import('@/pages/dashboard/DashboardPage'))

const mainRoutes: RouteObject[] = [
  {
    path: '/',
    element: (
      <AuthGuard>
        <AppLayout />
      </AuthGuard>
    ),
    children: [{ index: true, element: <Dashboard /> }],
  },
]

export default mainRoutes
