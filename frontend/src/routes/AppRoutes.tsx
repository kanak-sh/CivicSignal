import { Routes, Route } from 'react-router-dom'
import LandingPage from '../pages/LandingPage'
import LoginPage from '../pages/LoginPage'
import RegisterPage from '../pages/RegisterPage'
import ProtectedRoute from './ProtectedRoute'

function NotFoundPage() {
  return (
    <main className="flex min-h-screen items-center justify-center bg-[#f7f9fc] px-6">
      <div className="text-center">
        <h1 className="text-6xl font-bold text-[#123b52]">404</h1>
        <p className="mt-4 text-lg text-slate-600">
          The page you're looking for doesn't exist.
        </p>
        <a
          href="/"
          className="mt-6 inline-block rounded-lg bg-[#123b52] px-6 py-3 font-semibold text-white hover:bg-[#19536b]"
        >
          Back to Home
        </a>
      </div>
    </main>
  )
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<LandingPage />} />
      <Route path="/login" element={<LoginPage />} />
      <Route path="/register" element={<RegisterPage />} />

      <Route element={<ProtectedRoute />}>
        {/* Citizen and admin routes will be added here. */}
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  )
}

export default AppRoutes