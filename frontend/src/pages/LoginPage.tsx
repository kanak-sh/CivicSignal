import { useState, type FormEvent } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'

function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError('')
    setSubmitting(true)

    try {
      const user = await login({ email, password })

      if (user.role.toLowerCase() === 'admin') {
        navigate('/admin', { replace: true })
      } else {
        navigate('/citizen', { replace: true })
      }
    } catch {
      setError('Login failed. Please check your email and password.')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-[#f7f9fc] px-5 py-12">
      <div className="grid w-full max-w-5xl overflow-hidden rounded-3xl bg-white shadow-xl md:grid-cols-2">
        <section className="hidden flex-col justify-between bg-[#123b52] p-12 text-white md:flex">
          <Link to="/" className="text-2xl font-bold">
            Civic<span className="text-teal-300">Signal</span>
          </Link>

          <div>
            <p className="mb-4 text-sm font-semibold uppercase tracking-widest text-teal-300">
              Community problem discovery
            </p>
            <h1 className="text-4xl font-bold leading-tight">
              Your community. Your voice. Better decisions.
            </h1>
            <p className="mt-6 leading-7 text-slate-300">
              Sign in to report local problems, follow community issues, and
              stay informed about civic action.
            </p>
          </div>

          <p className="text-sm text-slate-400">
            From individual reports to community-wide insights.
          </p>
        </section>

        <section className="p-8 sm:p-12">
          <Link
            to="/"
            className="text-sm font-semibold text-[#168b8b] hover:underline"
          >
            ← Back to home
          </Link>

          <div className="mt-10">
            <h2 className="text-3xl font-bold text-[#123b52]">
              Welcome back
            </h2>
            <p className="mt-2 text-slate-500">
              Sign in to your CivicSignal account.
            </p>
          </div>

          <form onSubmit={handleSubmit} className="mt-8 space-y-5">
            <div>
              <label
                htmlFor="email"
                className="mb-2 block text-sm font-semibold text-slate-700"
              >
                Email address
              </label>
              <input
                id="email"
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="you@example.com"
                className="w-full rounded-xl border border-slate-200 px-4 py-3 outline-none transition focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
              />
            </div>

            <div>
              <label
                htmlFor="password"
                className="mb-2 block text-sm font-semibold text-slate-700"
              >
                Password
              </label>
              <input
                id="password"
                type="password"
                required
                autoComplete="current-password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder="Enter your password"
                className="w-full rounded-xl border border-slate-200 px-4 py-3 outline-none transition focus:border-teal-600 focus:ring-2 focus:ring-teal-100"
              />
            </div>

            {error && (
              <p
                role="alert"
                className="rounded-lg bg-red-50 px-4 py-3 text-sm text-red-700"
              >
                {error}
              </p>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="w-full rounded-xl bg-[#123b52] px-5 py-3 font-semibold text-white transition hover:bg-[#19536b] disabled:cursor-not-allowed disabled:opacity-60"
            >
              {submitting ? 'Signing in...' : 'Sign in'}
            </button>
          </form>

          <p className="mt-8 text-center text-sm text-slate-500">
            Don't have an account?{' '}
            <Link
              to="/register"
              className="font-semibold text-[#168b8b] hover:underline"
            >
              Create an account
            </Link>
          </p>
        </section>
      </div>
    </main>
  )
}

export default LoginPage