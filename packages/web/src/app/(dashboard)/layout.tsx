'use client'

import { useState } from 'react'
import Link from 'next/link'
import { usePathname } from 'next/navigation'
import { motion, AnimatePresence } from 'framer-motion'
import clsx from 'clsx'

interface NavItem {
  label: string
  href: string
  icon: string
}

const NAV_ITEMS: NavItem[] = [
  { label: 'Command Center', href: '/command-center', icon: '⊞' },
  { label: 'Infrastructure Intelligence', href: '/infrastructure', icon: '⚡' },
  { label: 'Transportation Cognition', href: '/transportation', icon: '🚦' },
  { label: 'Environmental Intelligence', href: '/environment', icon: '🌿' },
  { label: 'Disaster Response Coordination', href: '/disaster-response', icon: '🚨' },
  { label: 'Governance Console', href: '/governance', icon: '⚖' },
  { label: 'Digital Twin Visualization', href: '/digital-twin', icon: '🏙' },
  { label: 'Analytics & Insights', href: '/analytics', icon: '📊' },
  { label: 'Security & Governance', href: '/security', icon: '🔒' },
  { label: 'AI Agent Collaboration', href: '/agents', icon: '🤖' },
  { label: 'Utility Optimization', href: '/utility-optimization', icon: '🔧' },
  { label: 'Traffic Heatmaps', href: '/traffic-heatmaps', icon: '🗺' },
  { label: 'Sensor Intelligence', href: '/sensor-intelligence', icon: '📡' },
  { label: 'National Resilience', href: '/national-resilience', icon: '🛡' },
  { label: 'Infrastructure Risk', href: '/infrastructure-risk', icon: '⚠' },
  { label: 'Societal Intelligence', href: '/societal-intelligence', icon: '👥' },
  { label: 'Citizen Behavior', href: '/citizen-behavior', icon: '📈' },
  { label: 'Emergency Coordination', href: '/emergency', icon: '🚑' },
]

const container = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.03 },
  },
}

const itemVariant = {
  hidden: { opacity: 0, x: -20 },
  show: { opacity: 1, x: 0 },
}

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode
}) {
  const pathname = usePathname()
  const [sidebarOpen, setSidebarOpen] = useState(true)

  return (
    <div className="flex h-screen bg-gray-950 overflow-hidden">
      {/* Sidebar */}
      <AnimatePresence mode="wait">
        {sidebarOpen && (
          <motion.aside
            initial={{ width: 0, opacity: 0 }}
            animate={{ width: 260, opacity: 1 }}
            exit={{ width: 0, opacity: 0 }}
            transition={{ duration: 0.3, ease: 'easeInOut' }}
            className="flex-shrink-0 border-r border-cyber-blue/10 bg-gray-950 overflow-y-auto z-30"
          >
            <div className="p-4 border-b border-cyber-blue/10">
              <Link href="/command-center" className="block">
                <h1 className="text-xs font-bold tracking-[0.2em] text-cyber-blue text-glow-cyber">
                  CIVIC-AI
                </h1>
                <p className="text-[10px] text-gray-500 tracking-[0.15em] mt-0.5">
                  SINGULARITY
                </p>
              </Link>
            </div>
            <nav className="p-2">
              <motion.ul
                variants={container}
                initial="hidden"
                animate="show"
                className="space-y-0.5"
              >
                {NAV_ITEMS.map((item) => {
                  const isActive = pathname === item.href
                  return (
                    <motion.li key={item.href} variants={itemVariant}>
                      <Link
                        href={item.href}
                        className={clsx(
                          'flex items-center gap-3 px-3 py-2 rounded-lg text-xs transition-all duration-200 group',
                          isActive
                            ? 'bg-cyber-blue/10 text-cyber-blue border border-cyber-blue/20'
                            : 'text-gray-400 hover:text-gray-200 hover:bg-white/5 border border-transparent'
                        )}
                      >
                        <span className={clsx(
                          'text-base w-5 text-center',
                          isActive ? 'text-cyber-blue' : 'text-gray-600 group-hover:text-gray-400'
                        )}>
                          {item.icon}
                        </span>
                        <span className="truncate">{item.label}</span>
                        {isActive && (
                          <span className="ml-auto w-1.5 h-1.5 rounded-full bg-cyber-blue animate-pulse-dot" />
                        )}
                      </Link>
                    </motion.li>
                  )
                })}
              </motion.ul>
            </nav>
          </motion.aside>
        )}
      </AnimatePresence>

      {/* Sidebar toggle */}
      <button
        onClick={() => setSidebarOpen(!sidebarOpen)}
        className="fixed top-3 left-3 z-40 w-8 h-8 flex items-center justify-center rounded-lg bg-gray-900 border border-cyber-blue/20 text-cyber-blue hover:bg-cyber-blue/10 transition-colors"
      >
        {sidebarOpen ? '◀' : '▶'}
      </button>

      {/* Main content */}
      <main className="flex-1 overflow-y-auto overflow-x-hidden relative">
        <div className="absolute inset-0 grid-bg pointer-events-none opacity-50" />
        <div className="relative z-10 p-4 md:p-6 pt-12">
          {children}
        </div>
      </main>
    </div>
  )
}
