import type { Metadata } from 'next'
import LoginForm from './_components/LoginForm'

export const metadata: Metadata = { title: 'Login' }

export default function LoginPage() {
  return (
    <div className="w-full max-w-md px-4">
      <LoginForm />
    </div>
  )
}
