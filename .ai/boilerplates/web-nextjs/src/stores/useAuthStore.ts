'use client'

import { create } from 'zustand'
import { persist } from 'zustand/middleware'
import { User } from '@/types/models'

interface AuthStore {
  user: User | null
  isAuthenticated: boolean
  isLoading: boolean
  setAuth: (user: User) => void
  clearAuth: () => void
  setLoading: (loading: boolean) => void
}

export const useAuthStore = create<AuthStore>()(
  persist(
    (set) => ({
      user: null,
      isAuthenticated: false,
      isLoading: false,

      setAuth: (user) => set({ user, isAuthenticated: true, isLoading: false }),

      clearAuth: () => set({ user: null, isAuthenticated: false, isLoading: false }),

      setLoading: (loading) => set({ isLoading: loading }),
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({ user: state.user, isAuthenticated: state.isAuthenticated }),
    },
  ),
)
