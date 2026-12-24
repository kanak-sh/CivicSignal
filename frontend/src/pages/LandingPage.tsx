function LandingPage() {
  return (
    <main className="min-h-screen bg-[#f7f9fc] text-slate-900">
      {/* Navigation */}
      <header className="border-b border-slate-200 bg-white">
        <nav className="mx-auto flex max-w-7xl items-center justify-between px-6 py-5">
          <a href="#" className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#123b52] text-xl font-bold text-white">
              C
            </div>
            <span className="text-xl font-bold tracking-tight">
              Civic<span className="text-teal-600">Signal</span>
            </span>
          </a>

          <div className="hidden items-center gap-8 text-sm font-medium text-slate-600 md:flex">
            <a href="#how-it-works" className="hover:text-teal-700">
              How it works
            </a>
            <a href="#features" className="hover:text-teal-700">
              Features
            </a>
            <a href="#about" className="hover:text-teal-700">
              About
            </a>
          </div>

          <div className="flex items-center gap-3">
            <a
              href="#how-it-works"
              className="rounded-lg px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-100"
            >
              Explore
            </a>
            <a
              href="#how-it-works"
              className="rounded-lg bg-[#123b52] px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-[#19536b]"
            >
              Get started
            </a>
          </div>
        </nav>
      </header>

      {/* Hero */}
      <section className="relative overflow-hidden">
        <div className="mx-auto grid max-w-7xl items-center gap-14 px-6 py-20 md:grid-cols-2 md:py-28">
          <div>
            <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-teal-200 bg-teal-50 px-4 py-2 text-sm font-semibold text-teal-800">
              <span className="h-2 w-2 rounded-full bg-teal-500" />
              Building better communities together
            </div>

            <h1 className="max-w-xl text-5xl leading-tight font-bold tracking-tight text-[#123b52] md:text-6xl">
              Your community.
              <br />
              Your voice.
              <br />
              <span className="text-teal-600">Real change.</span>
            </h1>

            <p className="mt-7 max-w-lg text-lg leading-8 text-slate-600">
              Report local problems, discover shared community concerns, and
              help authorities prioritize the issues that matter most.
            </p>

            <div className="mt-9 flex flex-wrap gap-4">
              <a
                href="#how-it-works"
                className="rounded-xl bg-[#123b52] px-7 py-3.5 font-semibold text-white shadow-lg shadow-slate-900/10 transition hover:-translate-y-0.5 hover:bg-[#19536b]"
              >
                Explore CivicSignal
              </a>
              <a
                href="#features"
                className="rounded-xl border border-slate-300 bg-white px-7 py-3.5 font-semibold text-slate-700 transition hover:bg-slate-50"
              >
                Discover features
              </a>
            </div>

            <div className="mt-12 flex items-center gap-4 border-t border-slate-200 pt-7">
              <div className="flex -space-x-2">
                <div className="flex h-9 w-9 items-center justify-center rounded-full border-2 border-white bg-teal-100 text-sm font-bold text-teal-800">C</div>
                <div className="flex h-9 w-9 items-center justify-center rounded-full border-2 border-white bg-blue-100 text-sm font-bold text-blue-800">C</div>
                <div className="flex h-9 w-9 items-center justify-center rounded-full border-2 border-white bg-amber-100 text-sm font-bold text-amber-800">A</div>
              </div>
              <p className="text-sm text-slate-500">
                Connecting citizens and local administrators
              </p>
            </div>
          </div>

          {/* Hero visual */}
          <div className="relative">
            <div className="absolute -inset-5 rounded-[2rem] bg-teal-100/60 blur-2xl" />
            <div className="relative rounded-3xl border border-slate-200 bg-white p-5 shadow-2xl shadow-slate-900/10">
              <div className="flex items-center justify-between border-b border-slate-100 pb-5">
                <div>
                  <p className="text-sm font-semibold text-slate-800">
                    Community overview
                  </p>
                  <p className="mt-1 text-xs text-slate-500">
                    A clearer picture of local concerns
                  </p>
                </div>
                <span className="rounded-full bg-teal-50 px-3 py-1 text-xs font-semibold text-teal-700">
                  Illustrative preview
                </span>
              </div>

              <div className="mt-5 grid grid-cols-2 gap-3">
                <div className="rounded-2xl bg-slate-50 p-4">
                  <p className="text-xs text-slate-500">Community reports</p>
                  <p className="mt-2 text-3xl font-bold text-[#123b52]">128</p>
                  <p className="mt-1 text-xs text-slate-500">Reports submitted</p>
                </div>
                <div className="rounded-2xl bg-teal-50 p-4">
                  <p className="text-xs text-teal-700">Identified issues</p>
                  <p className="mt-2 text-3xl font-bold text-teal-800">24</p>
                  <p className="mt-1 text-xs text-teal-700">Community-wide concerns</p>
                </div>
              </div>

              <div className="mt-5 rounded-2xl border border-slate-100 p-4">
                <div className="mb-4 flex items-center justify-between">
                  <p className="text-sm font-semibold text-slate-800">
                    Common concerns
                  </p>
                  <span className="text-xs text-slate-400">Example data</span>
                </div>

                {[
                  { name: "Road damage", count: 42, width: "82%", color: "bg-teal-600" },
                  { name: "Waste management", count: 31, width: "65%", color: "bg-blue-500" },
                  { name: "Water supply", count: 18, width: "42%", color: "bg-amber-500" },
                ].map((item) => (
                  <div key={item.name} className="mb-5 last:mb-0">
                    <div className="mb-2 flex justify-between text-sm">
                      <span className="font-medium text-slate-700">{item.name}</span>
                      <span className="text-slate-500">{item.count}</span>
                    </div>
                    <div className="h-2 overflow-hidden rounded-full bg-slate-100">
                      <div
                        className={`h-full rounded-full ${item.color}`}
                        style={{ width: item.width }}
                      />
                    </div>
                  </div>
                ))}
              </div>

              <div className="mt-4 flex items-center gap-3 rounded-xl bg-[#123b52] p-4 text-white">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-white/15 text-lg">
                  ✓
                </div>
                <div>
                  <p className="text-sm font-semibold">Every report matters</p>
                  <p className="mt-1 text-xs text-slate-300">
                    Individual voices create community-wide insights.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section id="how-it-works" className="bg-white py-20">
        <div className="mx-auto max-w-7xl px-6">
          <div className="mx-auto max-w-2xl text-center">
            <p className="text-sm font-bold tracking-widest text-teal-700 uppercase">
              Simple process
            </p>
            <h2 className="mt-3 text-3xl font-bold text-[#123b52] md:text-4xl">
              From individual reports to community insights
            </h2>
            <p className="mt-4 leading-7 text-slate-600">
              CivicSignal helps turn scattered reports into organized,
              actionable community issues.
            </p>
          </div>

          <div className="mt-14 grid gap-6 md:grid-cols-3">
            {[
              {
                number: "01",
                title: "Report a problem",
                description: "Citizens submit local concerns with descriptions, categories, locations and photos.",
              },
              {
                number: "02",
                title: "Discover patterns",
                description: "Similar reports are analyzed to identify recurring problems across the community.",
              },
              {
                number: "03",
                title: "Prioritize action",
                description: "Administrators review community issues and coordinate action with departments.",
              },
            ].map((step) => (
              <article
                key={step.number}
                className="rounded-2xl border border-slate-200 bg-[#f9fbfd] p-8 transition hover:-translate-y-1 hover:shadow-lg"
              >
                <span className="text-sm font-bold text-teal-700">
                  STEP {step.number}
                </span>
                <h3 className="mt-5 text-xl font-bold text-[#123b52]">
                  {step.title}
                </h3>
                <p className="mt-3 leading-7 text-slate-600">
                  {step.description}
                </p>
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-20">
        <div className="mx-auto max-w-7xl px-6">
          <div className="max-w-2xl">
            <p className="text-sm font-bold tracking-widest text-teal-700 uppercase">
              Platform capabilities
            </p>
            <h2 className="mt-3 text-3xl font-bold text-[#123b52] md:text-4xl">
              A smarter way to understand local problems
            </h2>
          </div>

          <div className="mt-12 grid gap-5 sm:grid-cols-2 lg:grid-cols-4">
            {[
              ["01", "Citizen reporting", "Submit and track problems in your locality."],
              ["02", "Duplicate detection", "Identify similar reports about the same concern."],
              ["03", "Geographic insights", "Discover where community problems are concentrated."],
              ["04", "Administrative action", "Organize assignments and monitor issue progress."],
            ].map(([number, title, description]) => (
              <article key={number} className="rounded-2xl border border-slate-200 bg-white p-6">
                <span className="text-sm font-bold text-teal-700">{number}</span>
                <h3 className="mt-5 font-bold text-[#123b52]">{title}</h3>
                <p className="mt-3 text-sm leading-6 text-slate-600">{description}</p>
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* About */}
      <section id="about" className="bg-[#123b52] py-16 text-white">
        <div className="mx-auto flex max-w-7xl flex-col justify-between gap-8 px-6 md:flex-row md:items-center">
          <div className="max-w-2xl">
            <p className="text-sm font-bold tracking-widest text-teal-300 uppercase">
              CivicSignal
            </p>
            <h2 className="mt-3 text-3xl font-bold">
              Better understanding. Better priorities. Better communities.
            </h2>
            <p className="mt-4 leading-7 text-slate-300">
              A community problem discovery and prioritization system designed
              to connect citizen voices with informed administrative action.
            </p>
          </div>
          <a
            href="#how-it-works"
            className="inline-flex shrink-0 items-center justify-center rounded-xl bg-teal-500 px-7 py-3.5 font-semibold text-white transition hover:bg-teal-400"
          >
            Explore the platform
          </a>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-[#0d2c3e] py-7 text-center text-sm text-slate-400">
        © {new Date().getFullYear()} CivicSignal. From individual reports to
        community-wide insights.
      </footer>
    </main>
  )
}

export default LandingPage
