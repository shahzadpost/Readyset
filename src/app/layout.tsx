import type { Metadata, Viewport } from 'next';
import { Lexend } from 'next/font/google';
import { AppProvider } from '@/components/AppProvider';
import './globals.css';
import './magic.css';
import './adventure.css';
import './landing.css';

const lexend = Lexend({ subsets: ['latin'], weight: ['400', '600', '700'], variable: '--font-lexend' });

export const metadata: Metadata = {
  title: 'ReadySet: NAPLAN-style practice for Years 3, 5, 7 and 9',
  description: 'Adaptive NAPLAN-style practice tests (Numeracy, Language conventions, Reading) with clear results and targeted practice.',
};

export const viewport: Viewport = { width: 'device-width', initialScale: 1 };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en-AU" className={lexend.variable} data-look="adventure">
      <body>
        <a className="skip" href="#qmain">
          Skip to question
        </a>
        <AppProvider>{children}</AppProvider>
      </body>
    </html>
  );
}
