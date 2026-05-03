import { NextRequest, NextResponse } from 'next/server'

const PUBLIC_PATHS = ['/login', '/register', '/forgot-password']
const ADMIN_PATHS = ['/users', '/roles', '/permissions']

export function middleware(request: NextRequest) {
  const { pathname } = request.nextUrl

  // Allow public auth paths without token check
  if (PUBLIC_PATHS.some((p) => pathname.startsWith(p))) {
    return NextResponse.next()
  }

  // Check session cookie (set by backend on login)
  const token = request.cookies.get('token')?.value

  if (!token) {
    const loginUrl = new URL('/login', request.url)
    loginUrl.searchParams.set('from', pathname)
    return NextResponse.redirect(loginUrl)
  }

  // TODO: add role-based guard for admin paths when roles are available in the JWT payload
  // For now, admin paths are accessible to any authenticated user
  void ADMIN_PATHS

  return NextResponse.next()
}

export const config = {
  matcher: ['/((?!_next/static|_next/image|favicon.ico|api/).*)'],
}
