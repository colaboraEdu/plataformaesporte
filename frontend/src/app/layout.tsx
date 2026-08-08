import type { Metadata, Viewport } from "next";
import { Inter, JetBrains_Mono } from "next/font/google";
import { ThemeProvider } from "@/components/layout/theme-provider";
import { Toaster } from "@/components/ui/toaster";
import { QueryProvider } from "@/lib/query-provider";
import { CookieConsent } from "@/components/layout/cookie-consent";
import "@/styles/globals.css";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
});

const jetbrainsMono = JetBrains_Mono({
  subsets: ["latin"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "BetVision AI — Inteligência Esportiva",
  description:
    "Plataforma de análise estatística avançada, probabilidades e identificação de apostas de valor para futebol.",
  keywords: [
    "apostas esportivas",
    "análise de futebol",
    "probabilidades",
    "valor esperado",
    "estatísticas",
    "inteligência artificial",
  ],
  authors: [{ name: "BetVision AI" }],
  openGraph: {
    title: "BetVision AI — Inteligência Esportiva",
    description:
      "Transformamos dados em decisões. Análise probabilística avançada para futebol.",
    type: "website",
  },
};

export const viewport: Viewport = {
  themeColor: [
    { media: "(prefers-color-scheme: light)", color: "#ffffff" },
    { media: "(prefers-color-scheme: dark)", color: "#0f172a" },
  ],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="pt-BR" suppressHydrationWarning>
      <body className={`${inter.variable} ${jetbrainsMono.variable} font-sans antialiased`}>
        <ThemeProvider attribute="class" defaultTheme="system" enableSystem>
          <QueryProvider>
            {children}
            <CookieConsent />
            <Toaster />
          </QueryProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}
