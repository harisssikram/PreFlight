import { RootProvider } from 'fumadocs-ui/provider/next';
import { Banner } from 'fumadocs-ui/components/banner';
import './global.css';
import { Inter } from 'next/font/google';
import type { Metadata } from 'next';
import { siteUrl } from '@/lib/shared';

const inter = Inter({
  subsets: ['latin'],
});

export const metadata: Metadata = {
  title: {
    default: 'Preflight — Context Optimization Layer for AI Agents',
    template: '%s | Preflight',
  },
  description:
    'Compress everything your AI agent reads — tool outputs, logs, files, RAG chunks. Same answers, fraction of the tokens. Library, proxy, MCP server. Local-first. Apache 2.0.',
  metadataBase: new URL(siteUrl),
  alternates: {
    canonical: '/',
  },
  openGraph: {
    type: 'website',
    siteName: 'Preflight',
    title: 'Preflight — Context Optimization Layer for AI Agents',
    description:
      'Compress tool outputs, logs, files, and RAG chunks before they reach the LLM. 60–95% fewer tokens, same answers.',
    url: '/',
  },
  twitter: {
    card: 'summary_large_image',
    title: 'Preflight — Context Optimization Layer for AI Agents',
    description:
      'Compress tool outputs, logs, files, and RAG chunks before they reach the LLM. 60–95% fewer tokens, same answers.',
  },
};

export default function Layout({ children }: LayoutProps<'/'>) {
  return (
    <html lang="en" className={inter.className} suppressHydrationWarning>
      <body className="flex flex-col min-h-screen">
        <RootProvider>
          {/* Dismissible; Fumadocs remembers the dismissal per id in localStorage. */}
          <Banner id="preflight-local-quickstart">
            <a
              href="/docs/quickstart"
              className="font-medium underline-offset-4 hover:underline"
            >
              Set up Preflight from your local checkout →
            </a>
          </Banner>
          {children}
        </RootProvider>
      </body>
    </html>
  );
}
