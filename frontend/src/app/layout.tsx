import { Inter } from 'next/font/google'
import { Providers } from '@/providers'
import { Navigation } from '@/components/navigation'
import { Toaster } from '@/components/ui/toaster'
import './globals.css'

const inter = Inter({ subsets: ['latin'] })

export const metadata = {
  title: 'Yoronaur - न्यायसाथी | AI-Powered Legal Document Analysis',
  description: 'Democratizing legal justice for India\'s 1.4 billion citizens with AI-powered document analysis, risk assessment, and multilingual support.',
  keywords: 'legal document analysis, AI legal assistant, India legal tech, document risk assessment, legal compliance',
  authors: [{ name: 'Yoronaur Team' }],
  viewport: 'width=device-width, initial-scale=1',
  robots: 'index, follow',
  openGraph: {
    title: 'Yoronaur - AI-Powered Legal Document Analysis',
    description: 'Democratizing legal justice for India with AI-powered document analysis and risk assessment',
    type: 'website',
    locale: 'en_IN',
    url: 'https://yoronaur.com',
    siteName: 'Yoronaur',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Yoronaur - AI-Powered Legal Document Analysis',
    description: 'Democratizing legal justice for India with AI-powered document analysis',
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className={inter.className}>
        <Providers>
          <div className="min-h-screen bg-background">
            <Navigation />
            <main className="flex-1">
              {children}
            </main>
            <Toaster />
          </div>
        </Providers>
      </body>
    </html>
  )
}