import type { Metadata } from 'next'
import { Inter } from 'next/font/google'
import './globals.css'

const inter = Inter({ subsets: ['latin'], variable: '--font-inter' })

export const metadata: Metadata = {
  title: 'CIVIC-AI SINGULARITY | Autonomous National Infrastructure & Smart Civilization Intelligence Platform',
  description: 'Autonomous digital civilization operating system for national infrastructure management, urban intelligence, and AI-governed societal optimization.',
  keywords: ['civic-ai', 'smart city', 'infrastructure', 'digital twin', 'autonomous governance'],
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" className="dark">
      <body className={`${inter.variable} font-sans bg-gray-950 text-gray-100 antialiased`}>
        {children}
      </body>
    </html>
  )
}
