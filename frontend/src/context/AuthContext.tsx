import { createContext, useContext, useEffect, useState, type ReactNode } from 'react'
import api from '../services/api'
import type { User } from '../types'

interface AuthContextValue {
  user: User | null
  login: (email: string, password: string) => Promise<void>
  register: (name: string, email: string, password: string) => Promise<void>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

function isUser(value: unknown): value is User {
  if (!value || typeof value !== 'object') return false
  const candidate = value as Record<string, unknown>
  return typeof candidate.id === 'number'
    && typeof candidate.name === 'string'
    && typeof candidate.email === 'string'
    && typeof candidate.created_at === 'string'
}

function readStoredUser(): User | null {
  const token = localStorage.getItem('intellidocs_token')
  const savedUser = localStorage.getItem('intellidocs_user')
  if (!token || !savedUser) {
    localStorage.removeItem('intellidocs_token')
    localStorage.removeItem('intellidocs_user')
    return null
  }
  try {
    const user: unknown = JSON.parse(savedUser)
    if (isUser(user)) return user
  } catch {
    // Discard malformed persisted session data.
  }
  localStorage.removeItem('intellidocs_token')
  localStorage.removeItem('intellidocs_user')
  return null
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(readStoredUser)

  useEffect(() => {
    const clearSession = () => setUser(null)
    window.addEventListener('intellidocs:unauthorized', clearSession)
    return () => window.removeEventListener('intellidocs:unauthorized', clearSession)
  }, [])

  const saveSession = (token: string, nextUser: User) => {
    localStorage.setItem('intellidocs_token', token)
    localStorage.setItem('intellidocs_user', JSON.stringify(nextUser))
    setUser(nextUser)
  }

  const login = async (email: string, password: string) => {
    const response = await api.post('/api/auth/login', { email, password })
    saveSession(response.data.access_token, response.data.user)
  }

  const register = async (name: string, email: string, password: string) => {
    const response = await api.post('/api/auth/register', { name, email, password })
    saveSession(response.data.access_token, response.data.user)
  }

  const logout = () => {
    localStorage.removeItem('intellidocs_token')
    localStorage.removeItem('intellidocs_user')
    setUser(null)
  }

  return (
    <AuthContext.Provider value={{ user, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  )
}

export function useAuth() {
  const context = useContext(AuthContext)
  if (!context) throw new Error('useAuth must be used within AuthProvider')
  return context
}
