import { useMemo, useState } from 'react'
import axios from 'axios'
import {
  AlertCircle,
  Check,
  Clipboard,
  Database,
  Loader2,
  MessageCircle,
  Search,
  ShieldCheck,
  Sparkles,
  Target,
  User,
  Users,
  Wand2,
} from 'lucide-react'

const API_URL = 'http://localhost:8000/api/v1/process-query'

const promptLibrary = [
  {
    label: 'Personal loan conversion',
    product: 'Personal Loan',
    query:
      'Find high-value customers likely to convert for a personal loan this month and generate personalized WhatsApp messages.',
  },
  {
    label: 'Premium card upgrade',
    product: 'Credit Card',
    query:
      'Identify salary customers with strong credit scores who are good candidates for a premium credit card and create WhatsApp outreach drafts.',
  },
  {
    label: 'Fixed deposit campaign',
    product: 'Fixed Deposit',
    query:
      'Find customers with high savings balances who may be interested in a fixed deposit this month and generate personalized WhatsApp messages.',
  },
  {
    label: 'Wealth advisory outreach',
    product: 'Wealth',
    query:
      'Find affluent customers with recent large credits who are suitable for wealth advisory or investment products and draft WhatsApp messages.',
  },
  {
    label: 'Home loan prospects',
    product: 'Home Loan',
    query:
      'Find high-income customers with good credit scores who may qualify for a home loan and generate personalized WhatsApp messages.',
  },
]

const formatCurrency = (value) =>
  new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(Number(value || 0))

function App() {
  const [query, setQuery] = useState(promptLibrary[0].query)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [copiedKey, setCopiedKey] = useState(null)

  const messagesByName = useMemo(() => {
    const messages = result?.messages || []
    return new Map(messages.map((message) => [message.customer_name, message]))
  }, [result])

  const qualifiedCount = result?.scored_customers?.length || 0
  const messageCount = result?.messages?.length || 0
  const topScore = result?.scored_customers?.[0]?.conversion_probability || 0

  const handleProcessQuery = async (e, useDemoData = false) => {
    e.preventDefault()
    if (!query.trim()) return

    setLoading(true)
    setError(null)
    setResult(null)
    setCopiedKey(null)

    try {
      const response = await axios.post(API_URL, {
        query,
        use_demo_data: useDemoData,
      })

      if (response.data.errors) {
        setError(response.data.errors)
      }

      setResult(response.data)
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          err.message ||
          'Unable to connect to the CRM agent backend.',
      )
    } finally {
      setLoading(false)
    }
  }

  const handleCopy = async (key, message) => {
    if (!message) return

    try {
      await navigator.clipboard.writeText(message)
      setCopiedKey(key)
      window.setTimeout(() => setCopiedKey(null), 1800)
    } catch {
      setError('Copy failed because clipboard access is blocked in this browser.')
    }
  }

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-5 px-6 py-6 lg:flex-row lg:items-center lg:justify-between">
          <div>
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-lg bg-blue-700 text-white">
                <Target size={24} />
              </div>
              <div>
                <p className="text-xs font-semibold uppercase tracking-wide text-blue-700">
                  Agentic Banking CRM
                </p>
                <h1 className="text-2xl font-bold text-slate-950">
                  Relationship Manager Workbench
                </h1>
              </div>
            </div>
            <p className="mt-3 max-w-3xl text-sm text-slate-600">
              Convert natural-language campaign goals into customer retrieval,
              lead scoring, product recommendations, and ready-to-send WhatsApp
              outreach.
            </p>
          </div>

          <div className="grid grid-cols-3 gap-3 text-sm">
            <div className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
              <p className="text-xs text-slate-500">Qualified leads</p>
              <p className="mt-1 text-xl font-bold">{qualifiedCount}</p>
            </div>
            <div className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
              <p className="text-xs text-slate-500">Top score</p>
              <p className="mt-1 text-xl font-bold">{topScore}/100</p>
            </div>
            <div className="rounded-lg border border-slate-200 bg-slate-50 px-4 py-3">
              <p className="text-xs text-slate-500">Drafts</p>
              <p className="mt-1 text-xl font-bold">{messageCount}</p>
            </div>
          </div>
        </div>
      </header>

      <main className="mx-auto grid max-w-7xl gap-6 px-6 py-6 xl:grid-cols-[360px_1fr]">
        <aside className="space-y-6">
          <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <div className="mb-4 flex items-center gap-2">
              <Sparkles className="text-blue-700" size={20} />
              <h2 className="font-semibold">Ready-to-use campaigns</h2>
            </div>

            <div className="space-y-3">
              {promptLibrary.map((prompt) => (
                <button
                  key={prompt.label}
                  type="button"
                  onClick={() => setQuery(prompt.query)}
                  className="w-full rounded-lg border border-slate-200 bg-white p-4 text-left transition hover:border-blue-300 hover:bg-blue-50"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div>
                      <p className="font-medium text-slate-900">{prompt.label}</p>
                      <p className="mt-1 text-xs font-semibold uppercase tracking-wide text-blue-700">
                        {prompt.product}
                      </p>
                    </div>
                    <Wand2 className="mt-1 text-slate-400" size={18} />
                  </div>
                  <p className="mt-3 text-sm leading-6 text-slate-600">
                    {prompt.query}
                  </p>
                </button>
              ))}
            </div>
          </section>

          <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
            <h2 className="font-semibold">Workflow coverage</h2>
            <div className="mt-4 space-y-4 text-sm text-slate-600">
              <div className="flex gap-3">
                <Database className="mt-0.5 text-blue-700" size={18} />
                <span>SQL tool retrieves customer, account, and transaction signals.</span>
              </div>
              <div className="flex gap-3">
                <Users className="mt-0.5 text-blue-700" size={18} />
                <span>Agent scores high-value customers with transparent heuristics.</span>
              </div>
              <div className="flex gap-3">
                <ShieldCheck className="mt-0.5 text-blue-700" size={18} />
                <span>Messages include eligibility caveats and RM follow-up language.</span>
              </div>
            </div>
          </section>
        </aside>

        <section className="space-y-6">
          <form
            onSubmit={(e) => handleProcessQuery(e)}
            className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm"
          >
            <div className="mb-3 flex items-center justify-between gap-3">
              <div>
                <h2 className="font-semibold">Campaign instruction</h2>
                <p className="mt-1 text-sm text-slate-500">
                  Select a scenario or enter a custom RM request.
                </p>
              </div>
              <div className="flex flex-wrap gap-2">
                <button
                  type="button"
                  disabled={loading}
                  onClick={(e) => handleProcessQuery(e, true)}
                  className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-4 py-3 text-sm font-semibold text-slate-700 transition hover:border-blue-300 hover:bg-blue-50 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  <ShieldCheck size={18} />
                  Demo fallback
                </button>
                <button
                  type="submit"
                  disabled={loading}
                  className="inline-flex items-center gap-2 rounded-lg bg-blue-700 px-5 py-3 text-sm font-semibold text-white transition hover:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-60"
                >
                  {loading ? <Loader2 className="animate-spin" size={18} /> : <Search size={18} />}
                  {loading ? 'Running agent' : 'Run agent'}
                </button>
              </div>
            </div>

            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              rows={4}
              className="w-full resize-none rounded-lg border border-slate-300 px-4 py-3 text-sm leading-6 text-slate-800 outline-none transition focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
              placeholder="Example: Find affluent customers suitable for wealth advisory and draft outreach."
            />
          </form>

          {error && (
            <div className="flex items-start gap-3 rounded-lg border border-red-200 bg-red-50 p-4">
              <AlertCircle className="mt-0.5 text-red-600" size={20} />
              <div>
                <h3 className="font-semibold text-red-900">Agent workflow warning</h3>
                <p className="mt-1 text-sm text-red-700">{error}</p>
              </div>
            </div>
          )}

          {!result && !loading && (
            <div className="rounded-lg border border-dashed border-slate-300 bg-white p-10 text-center">
              <MessageCircle className="mx-auto text-slate-400" size={40} />
              <h2 className="mt-4 text-lg font-semibold">Ready for a campaign run</h2>
              <p className="mx-auto mt-2 max-w-xl text-sm leading-6 text-slate-500">
                Choose a prompt from the library, run the agent, and review the
                extracted criteria, scored customers, product fit, and WhatsApp
                drafts here.
              </p>
            </div>
          )}

          {result && (
            <div className="space-y-6">
              {result.demo_mode && (
                <div className="flex items-start gap-3 rounded-lg border border-amber-200 bg-amber-50 p-4">
                  <ShieldCheck className="mt-0.5 text-amber-700" size={20} />
                  <div>
                    <h3 className="font-semibold text-amber-950">Demo fallback mode</h3>
                    <p className="mt-1 text-sm text-amber-800">
                      This result uses deterministic seeded demo data for a reliable walkthrough.
                    </p>
                  </div>
                </div>
              )}

              <section className="rounded-lg border border-slate-200 bg-white p-5 shadow-sm">
                <div className="mb-4 flex items-center gap-2">
                  <Target className="text-purple-600" size={20} />
                  <h2 className="font-semibold">Extracted intent</h2>
                </div>
                <div className="grid gap-3 md:grid-cols-3">
                  {Object.entries(result.extracted_criteria || {}).map(([key, value]) => (
                    <div key={key} className="rounded-lg border border-purple-100 bg-purple-50 p-4">
                      <p className="text-xs font-semibold uppercase tracking-wide text-purple-500">
                        {key.replace('_', ' ')}
                      </p>
                      <p className="mt-2 font-medium capitalize text-purple-950">
                        {value || 'Not specified'}
                      </p>
                    </div>
                  ))}
                </div>
              </section>

              <section>
                <div className="mb-4 flex items-center justify-between gap-3">
                  <div className="flex items-center gap-2">
                    <User className="text-blue-700" size={22} />
                    <h2 className="text-lg font-semibold">
                      Qualified leads and outreach
                    </h2>
                  </div>
                  <span className="rounded-full bg-blue-100 px-3 py-1 text-sm font-semibold text-blue-800">
                    {qualifiedCount} leads
                  </span>
                </div>

                {qualifiedCount === 0 ? (
                  <div className="rounded-lg border border-slate-200 bg-white p-6 text-sm text-slate-600">
                    No qualified leads were returned for this request. Try a broader
                    scenario or check whether the database has enough seeded data.
                  </div>
                ) : (
                  <div className="space-y-4">
                    {result.scored_customers.map((customer) => {
                      const message = messagesByName.get(customer.name)
                      const messageText = message?.whatsapp_message || ''
                      const copyKey = String(customer.customer_id || customer.name)
                      const copied = copiedKey === copyKey

                      return (
                        <article
                          key={copyKey}
                          className="overflow-hidden rounded-lg border border-slate-200 bg-white shadow-sm"
                        >
                          <div className="grid lg:grid-cols-[320px_1fr]">
                            <div className="border-b border-slate-200 bg-slate-50 p-5 lg:border-b-0 lg:border-r">
                              <div className="flex items-start justify-between gap-3">
                                <div>
                                  <h3 className="text-lg font-bold text-slate-950">
                                    {customer.name}
                                  </h3>
                                  <p className="mt-1 text-sm text-slate-500">
                                    {customer.employment_status || 'Customer'}
                                  </p>
                                </div>
                                <span className="rounded-full bg-green-100 px-3 py-1 text-xs font-semibold text-green-800">
                                  {customer.conversion_probability}/100
                                </span>
                              </div>

                              <dl className="mt-5 space-y-3 text-sm">
                                <div className="flex justify-between gap-4">
                                  <dt className="text-slate-500">Income</dt>
                                  <dd className="font-semibold">
                                    {formatCurrency(customer.annual_income)}
                                  </dd>
                                </div>
                                <div className="flex justify-between gap-4">
                                  <dt className="text-slate-500">Credit score</dt>
                                  <dd className="font-semibold">{customer.credit_score}</dd>
                                </div>
                                <div className="flex justify-between gap-4 border-t border-slate-200 pt-3">
                                  <dt className="text-slate-500">Product</dt>
                                  <dd className="font-semibold capitalize text-blue-700">
                                    {message?.product || customer.recommended_product}
                                  </dd>
                                </div>
                              </dl>

                              <div className="mt-5 border-t border-slate-200 pt-4">
                                <p className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                                  Reason codes
                                </p>
                                <div className="mt-3 flex flex-wrap gap-2">
                                  {(customer.reason_codes || []).map((reason) => (
                                    <span
                                      key={reason}
                                      className="rounded-full bg-blue-100 px-3 py-1 text-xs font-semibold text-blue-800"
                                    >
                                      {reason}
                                    </span>
                                  ))}
                                </div>
                              </div>
                            </div>

                            <div className="p-5">
                              <div className="mb-4 flex items-center justify-between gap-3">
                                <div className="flex items-center gap-2">
                                  <MessageCircle className="text-green-600" size={20} />
                                  <h4 className="font-semibold">WhatsApp draft</h4>
                                </div>
                                <button
                                  type="button"
                                  onClick={() => handleCopy(copyKey, messageText)}
                                  className="inline-flex items-center gap-2 rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-semibold text-slate-700 transition hover:border-blue-300 hover:bg-blue-50"
                                >
                                  {copied ? <Check size={16} /> : <Clipboard size={16} />}
                                  {copied ? 'Copied' : 'Copy'}
                                </button>
                              </div>

                              <div className="rounded-lg bg-[#e5ddd5] p-4">
                                <div className="whitespace-pre-wrap rounded-lg bg-white p-4 text-sm leading-6 text-slate-800 shadow-sm">
                                  {messageText || 'Message generation pending.'}
                                </div>
                              </div>
                            </div>
                          </div>
                        </article>
                      )
                    })}
                  </div>
                )}
              </section>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}

export default App
