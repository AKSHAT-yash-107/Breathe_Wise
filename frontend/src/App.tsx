import { useCallback, useEffect, useMemo, useState } from 'react'
import type { ReactNode } from 'react'
import {
  Activity, ArrowDownRight, ArrowUpRight, Bell, Bike, Building2, CarFront,
  Check, ChevronDown, Cloud, CloudSun, Compass, Gauge, Home, Leaf, LoaderCircle,
  MapPin, Menu, RefreshCw, Search, ShieldCheck, Sparkles, Wind, X,
  Sun, Moon, PanelLeftClose, PanelLeftOpen,
} from 'lucide-react'
import {
  Area, AreaChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis,
} from 'recharts'
import { Button } from './components/ui/button'
import { Card, CardContent, CardHeader, CardTitle } from './components/ui/card'

type Advice = { summary: string; outdoor: string[]; indoor: string[]; sustainable: string[]; caution?: string }
type Analysis = {
  location: { name: string; admin1?: string; country?: string; latitude: number; longitude: number; timezone?: string }
  current: Record<string, number | string | null>
  current_units: Record<string, string>
  hourly: { time?: string[]; us_aqi?: (number | null)[] }
  profile: { label: string; tone: string; description: string; emoji: string }
  advice: Advice
  ai_used: boolean
  source: string
}

const routines = ['Student / campus', 'Office commuter', 'Work from home', 'Outdoor worker', 'Family / caregiver']
const homes = ['Apartment / flat', 'Independent house', 'Shared accommodation / hostel', 'Other']
const pollutants = [
  { key: 'pm2_5', label: 'PM2.5', unit: 'µg/m³', note: 'Fine particles', icon: Wind },
  { key: 'pm10', label: 'PM10', unit: 'µg/m³', note: 'Coarse particles', icon: Cloud },
  { key: 'nitrogen_dioxide', label: 'NO₂', unit: 'µg/m³', note: 'Traffic emissions', icon: CarFront },
  { key: 'ozone', label: 'O₃', unit: 'µg/m³', note: 'Ground-level ozone', icon: CloudSun },
]

function valueOf(data: Analysis | null, key: string) {
  const value = data?.current[key]
  return typeof value === 'number' ? value : null
}
function formatValue(value: number | null, digits = 1) {
  return value === null ? '—' : value.toFixed(digits)
}
function toneColor(tone: string) {
  if (tone === 'good') return '#6ee7b7'
  if (tone === 'moderate') return '#facc75'
  if (tone === 'sensitive') return '#fb923c'
  return '#fb7185'
}

export default function App() {
    const [sidebarExpanded, setSidebarExpanded] = useState(false)
  const [city, setCity] = useState('Bhubaneswar')
  const [lifestyle, setLifestyle] = useState(routines[0])
  const [household, setHousehold] = useState(homes[2])
  const [data, setData] = useState<Analysis | null>(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [isDark, setIsDark] = useState(() => {
  return localStorage.getItem('breathewise-theme') !== 'light'
})

useEffect(() => {
  document.documentElement.classList.toggle('light', !isDark)
  localStorage.setItem('breathewise-theme', isDark ? 'dark' : 'light')
}, [isDark])
  const analyze = useCallback(async (target = city) => {
    if (!target.trim()) return
    setLoading(true)
    setError('')
    try {
      const params = new URLSearchParams({ city: target.trim(), lifestyle, household })
      const response = await fetch('/api/analyze?' + params.toString())
      const payload = await response.json()
      if (!response.ok) throw new Error(payload.detail || 'Unable to load air-quality data.')
      setData(payload)
      setCity(payload.location.name)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Something went wrong. Please retry.')
    } finally {
      setLoading(false)
    }
  }, [city, lifestyle, household])

  useEffect(() => { void analyze('Bhubaneswar') }, []) // initial city snapshot

  const chartData = useMemo(() => {
    const times = data?.hourly.time ?? []
    const values = data?.hourly.us_aqi ?? []
    return times.slice(0, 18).map((time, index) => ({
      time: new Date(time).toLocaleTimeString([], { hour: 'numeric' }),
      aqi: values[index] ?? null,
    })).filter((item) => item.aqi !== null)
  }, [data])

  const aqi = valueOf(data, 'us_aqi')
  const aqiTone = data ? toneColor(data.profile.tone) : '#6ee7b7'
  const localTime = data?.current.time ? new Date(data.current.time).toLocaleString([], { weekday: 'short', hour: 'numeric', minute: '2-digit' }) : '—'

  return (
    <div className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? 'sidebar-open' : ''} ${sidebarExpanded ? 'sidebar-expanded' : ''}`}>
        <div className="brand-lockup">
          <div className="brand-symbol"><Wind size={19} strokeWidth={2.4} /></div>
          <div>
            <div className="brand-name">BREATHE<span>WISE</span></div>
            <div className="brand-caption">AIR INTELLIGENCE</div>
          </div>
          <button
            className="sidebar-toggle"
            type="button"
            onClick={() => setSidebarExpanded((expanded) => !expanded)}
            aria-label={sidebarExpanded ? 'Collapse sidebar' : 'Expand sidebar'}
            title={sidebarExpanded ? 'Collapse sidebar' : 'Expand sidebar'}
          >
            {sidebarExpanded ? <PanelLeftClose size={17} /> : <PanelLeftOpen size={17} />}
          </button>
          <button
            className="mobile-close"
            type="button"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close navigation"
          >
            <X size={18} />
          </button>
        </div>

        <div className="nav-label">WORKSPACE</div>
        <nav className="side-nav" aria-label="Main navigation">
          <a className="nav-item active" href="#overview" onClick={() => setSidebarOpen(false)}>
            <Gauge size={18} /> <span>Overview</span><span className="nav-active-dot" />
          </a>
          <a className="nav-item" href="#pollutants" onClick={() => setSidebarOpen(false)}>
            <Activity size={18} /> <span>Pollutants</span>
          </a>
          <a className="nav-item" href="#forecast" onClick={() => setSidebarOpen(false)}>
            <CloudSun size={18} /> <span>Forecast</span>
          </a>
          <a className="nav-item" href="#playbook" onClick={() => setSidebarOpen(false)}>
            <Leaf size={18} /> <span>Clean-air plan</span>
          </a>
        </nav>

        <div className="sidebar-bottom">
          <div className="data-status"><span className="live-dot" /> AIR QUALITY MONITORING</div>
          <p>{data?.location.name ?? 'Bhubaneswar'} · {loading ? 'Updating' : 'Live snapshot'}</p>
          <div className="sidebar-footer">
            <button
              className="icon-button"
              type="button"
              title={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
              aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
              onClick={() => setIsDark((value) => !value)}
            >
              {isDark ? <Sun size={16} /> : <Moon size={16} />}
            </button>
            <div className="avatar" title="BreatheWise profile">BW</div>
          </div>
        </div>
      </aside>

      {sidebarOpen && <button className="mobile-scrim" onClick={() => setSidebarOpen(false)} aria-label="Close menu" />}

     <main
  className={`main-area ${sidebarExpanded ? 'sidebar-expanded' : ''}`}
  id="overview"
>
        <header className="topbar">
  <div className="topbar-left">
    <button
      className="mobile-menu"
      onClick={() => setSidebarOpen(true)}
      aria-label="Open navigation"
    >
      <Menu size={20} />
    </button>

    <div className="status-strip">
      <span className="status-live">
        <span className="live-dot" /> AIR QUALITY MONITORING
      </span>
      <span className="status-divider" />
      <span>{data?.location.name ?? 'Bhubaneswar'}</span>
    </div>
  </div>

  <div className="topbar-right">
    <div className="sync-indicator">
      <span className="live-dot" />
      {loading ? 'SYNCING DATA' : 'LIVE DATA'}
    </div>

    <button
      className="icon-button"
      aria-label={isDark ? 'Switch to light mode' : 'Switch to dark mode'}
      onClick={() => setIsDark((value) => !value)}
    >
      {isDark ? <Sun size={17} /> : <Moon size={17} />}
    </button>

    <div className="avatar">BW</div>
  </div>
</header>

        <div className="page-content">
          <section className="page-heading">
            <div><div className="eyebrow"><span className="eyebrow-line" /> CITY CONDITIONS / REAL-TIME</div><h1>Know your air.<br /><em>Own your day.</em></h1><p>Environmental intelligence translated into everyday decisions.</p></div>
            <form className="location-search" onSubmit={(e) => { e.preventDefault(); void analyze() }}>
              <MapPin size={17} /><input aria-label="Search city" value={city} onChange={(e) => setCity(e.target.value)} placeholder="Search city or location" /><Button type="submit" size="sm" disabled={loading}>{loading ? <LoaderCircle className="spin" size={15} /> : <Search size={15} />} <span>Analyze</span></Button>
            </form>
          </section>

          <section className="preferences-panel" aria-labelledby="preferences-title">
            <div className="preferences-heading">
              <div>
                <div className="eyebrow">PERSONALIZATION</div>
                <h2 id="preferences-title">Make the advice fit your day</h2>
                <p>These preferences are sent with every air-quality analysis.</p>
              </div>
              <span className="preferences-badge"><Sparkles size={13} /> PERSONALIZED</span>
            </div>
            <form
              className="preferences-controls"
              onSubmit={(e) => {
                e.preventDefault()
                void analyze()
              }}
            >
              <label className="preference-field">
                <span>YOUR DAILY ROUTINE</span>
                <select value={lifestyle} onChange={(e) => setLifestyle(e.target.value)}>
                  {routines.map((routine) => <option key={routine} value={routine}>{routine}</option>)}
                </select>
              </label>
              <label className="preference-field">
                <span>YOUR LIVING SPACE</span>
                <select value={household} onChange={(e) => setHousehold(e.target.value)}>
                  {homes.map((home) => <option key={home} value={home}>{home}</option>)}
                </select>
              </label>
              <Button type="submit" disabled={loading}>
                {loading ? <LoaderCircle className="spin" size={15} /> : <RefreshCw size={15} />}
                <span>Update advice</span>
              </Button>
            </form>
          </section>

          {error && <div className="error-banner"><span>{error}</span><button onClick={() => void analyze()}><RefreshCw size={14} /> Retry</button></div>}

          <section className="dashboard-grid">
            <Card className="aqi-hero">
              <div className="hero-gridlines" />
              <div className="hero-topline"><span className="hero-kicker"><span className="live-dot" /> CURRENT AIR QUALITY / US AQI</span><span className="hero-date">{localTime} LOCAL</span></div>
              <div className="hero-main">
                <div><div className="aqi-value" style={{ color: aqiTone }}>{aqi === null ? '—' : Math.round(aqi)}</div><div className="aqi-label" style={{ color: aqiTone }}>{data?.profile.label ?? 'Waiting for live reading'}</div><p className="aqi-description">{data?.profile.description ?? 'Fetching the latest air-quality conditions for your city.'}</p></div>
                <div className="aqi-orbit" style={{ ['--aqi-color' as string]: aqiTone }}><div className="orbit-ring ring-one" /><div className="orbit-ring ring-two" /><div className="orbit-center"><Wind size={31} /><span>AQI</span></div><div className="orbit-satellite" /></div>
              </div>
              <div className="hero-bottom"><div className="hero-location"><MapPin size={15} /><span>{data ? `${data.location.name}${data.location.admin1 ? `, ${data.location.admin1}` : ''}, ${data.location.country ?? ''}` : 'Bhubaneswar, India'}</span></div><div className="hero-provider">SOURCE VERIFIED <ShieldCheck size={14} /></div></div>
            </Card>

            <Card className="city-card">
              <CardHeader><div className="card-kicker">YOUR LOCATION</div><CardTitle>Local air snapshot</CardTitle></CardHeader>
              <CardContent>
                <div className="city-visual"><div className="city-sun"><CloudSun size={29} /></div><div className="city-skyline"><span /><span /><span /><span /><span /><span /><span /></div><div className="city-label"><strong>{data?.location.name ?? 'Bhubaneswar'}</strong><small>{data?.location.country ?? 'India'} · {data?.location.timezone ?? 'Local time'}</small></div></div>
                <div className="city-coordinates"><span>LATITUDE <b>{data?.location.latitude.toFixed(3) ?? '—'}</b></span><span>LONGITUDE <b>{data?.location.longitude.toFixed(3) ?? '—'}</b></span></div>
                <div className="city-updated"><span className="live-dot" /> Latest provider reading <span>{localTime}</span></div>
              </CardContent>
            </Card>
          </section>

          <section className="section-block" id="pollutants">
            <div className="section-heading"><div><div className="eyebrow">01 / WHAT'S IN THE AIR</div><h2>Pollutant breakdown</h2></div><span className="section-meta">CURRENT CONCENTRATIONS</span></div>
            <div className="pollutant-grid">
              {pollutants.map(({ key, label, unit, note, icon: Icon }) => {
                const val = valueOf(data, key)
                return <Card className="pollutant-card" key={key}><CardContent><div className="pollutant-top"><span className="pollutant-icon"><Icon size={17} /></span><span className="pollutant-unit">{unit}</span></div><div className="pollutant-value">{formatValue(val)}</div><div className="pollutant-name">{label}</div><div className="pollutant-note">{note}</div><div className="pollutant-track"><span style={{ width: `${Math.min(100, Math.max(6, (val ?? 0) / (key === 'pm2_5' ? 75 : key === 'pm10' ? 150 : 100) * 100))}%` }} /></div></CardContent></Card>
              })}
            </div>
            <div className="secondary-pollutants"><span>ALSO MONITORING</span><div>EU AQI <b>{formatValue(valueOf(data, 'european_aqi'), 0)}</b></div><div>CO <b>{formatValue(valueOf(data, 'carbon_monoxide'))}</b> <small>µg/m³</small></div><div>SO₂ <b>{formatValue(valueOf(data, 'sulphur_dioxide'))}</b> <small>µg/m³</small></div></div>
          </section>

          <section className="lower-grid" id="forecast">
            <Card className="forecast-card">
              <CardHeader className="forecast-header"><div><div className="eyebrow">02 / SHORT-TERM OUTLOOK</div><CardTitle>Air quality forecast</CardTitle><p>Hourly US AQI · next available readings</p></div><div className="forecast-tag"><Activity size={14} /> HOURLY</div></CardHeader>
              <CardContent><div className="chart-wrap">{chartData.length ? <ResponsiveContainer width="100%" height="220"><AreaChart data={chartData} margin={{ top: 12, right: 8, left: -22, bottom: 0 }}><defs><linearGradient id="aqiFill" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#5ee0b1" stopOpacity={0.24} /><stop offset="95%" stopColor="#5ee0b1" stopOpacity={0} /></linearGradient></defs><CartesianGrid stroke="#ffffff0b" vertical={false} /><XAxis dataKey="time" axisLine={false} tickLine={false} tick={{ fill: '#718096', fontSize: 11 }} dy={10} /><YAxis axisLine={false} tickLine={false} tick={{ fill: '#718096', fontSize: 11 }} /><Tooltip contentStyle={{ background: '#172235', border: '1px solid #ffffff1a', borderRadius: 12, color: '#e5edf7' }} labelStyle={{ color: '#9fb0c7' }} /><Area type="monotone" dataKey="aqi" stroke="#68e1b7" strokeWidth={2.5} fill="url(#aqiFill)" activeDot={{ r: 5, fill: '#68e1b7', stroke: '#101a29', strokeWidth: 3 }} /></AreaChart></ResponsiveContainer> : <div className="chart-empty">{loading ? 'Loading hourly outlook…' : 'Forecast data will appear when available.'}</div>}</div><div className="chart-footnote"><span><span className="legend-dot" /> US AQI forecast</span><span>Source: Open-Meteo</span></div></CardContent>
            </Card>
            <Card className="impact-summary">
              <CardHeader><div className="eyebrow">03 / YOUR ENVIRONMENT</div><CardTitle>Today's air briefing</CardTitle></CardHeader>
              <CardContent><div className="briefing-icon"><Sparkles size={18} /></div><p className="briefing-copy">{data?.advice.summary ?? 'Your personalized briefing will appear here once live air data is available.'}</p><div className="briefing-divider" /><div className="briefing-meta"><span>INTELLIGENCE MODE</span><b className={data?.ai_used ? 'ai-mode' : ''}>{data?.ai_used ? '✳ GROQ AI' : 'RULE-BASED GUIDANCE'}</b></div><div className="briefing-meta"><span>PERSONALIZED FOR</span><b>{lifestyle}</b></div></CardContent>
            </Card>
          </section>

          <section className="section-block playbook-section" id="playbook">
            <div className="section-heading"><div><div className="eyebrow">04 / BUILT AROUND YOUR ROUTINE</div><h2>Your clean-air playbook</h2></div><span className="ai-chip"><Sparkles size={13} /> {data?.ai_used ? 'AI PERSONALIZED' : 'SMART GUIDANCE'}</span></div>
            <div className="advice-grid">
              <AdviceCard icon={<Bike size={18} />} number="01" title="Outside, smarter" subtitle="Lower-exposure routines and cleaner ways to move." items={data?.advice.outdoor ?? []} />
              <AdviceCard icon={<Home size={18} />} number="02" title="A healthier home" subtitle="Practical indoor air-quality improvements." items={data?.advice.indoor ?? []} />
              <AdviceCard icon={<Leaf size={18} />} number="03" title="Lighter footprint" subtitle="Small choices with a wider environmental impact." items={data?.advice.sustainable ?? []} />
            </div>
            {data?.advice.caution && <div className="safety-note"><ShieldCheck size={15} /><span>{data.advice.caution}</span></div>}
          </section>

          <footer className="page-footer"><div className="footer-brand"><span className="brand-symbol small"><Wind size={13} /></span> BREATHEWISE</div><span>OPEN-METEO AIR QUALITY API <i /> GENERAL INFORMATION ONLY · FOLLOW OFFICIAL LOCAL ADVISORIES</span><span>BUILT FOR PROMPTWARS / CHALLENGE 06</span></footer>
        </div>
      </main>
    </div>
  )
}

function AdviceCard({ icon, number, title, subtitle, items }: { icon: ReactNode; number: string; title: string; subtitle: string; items: string[] }) {
  return <Card className="advice-card"><CardHeader><div className="advice-card-top"><span className="advice-icon">{icon}</span><span className="advice-number">{number} / ACTIONS</span></div><CardTitle>{title}</CardTitle><p>{subtitle}</p></CardHeader><CardContent><div className="advice-list">{(items.length ? items : ['Personalized actions will appear after the air-quality analysis.']).map((item, index) => <div className="advice-row" key={`${number}-${index}`}><span className="advice-check"><Check size={12} /></span><p>{item}</p></div>)}</div></CardContent></Card>
}
