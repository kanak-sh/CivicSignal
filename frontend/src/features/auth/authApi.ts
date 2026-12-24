import api from '../../api/axios'

export interface RegisterData {
  full_name: string
  email: string
  password: string
  phone: string
}

export interface LoginData {
  email: string
  password: string
}

export interface AuthToken {
  access_token: string
  token_type: string
}

export interface User {
  id: string
  full_name: string
  email: string
  phone: string | null
  role: string
  is_active: boolean
}

export const registerUser = async (data: RegisterData) => {
  const response = await api.post('/auth/register', data)
  return response.data
}

export const loginUser = async (data: LoginData): Promise<AuthToken> => {
  const response = await api.post<AuthToken>('/auth/login', data)
  return response.data
}

export const getCurrentUser = async (): Promise<User> => {
  const response = await api.get<User>('/users/me')
  return response.data
}