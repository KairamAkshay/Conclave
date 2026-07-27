import type { Metadata } from "next";
import { Geist, Geist_Mono, Inter } from "next/font/google";
import "./globals.css";
import { AppShell } from "@/components/layout/AppShell";

const inter = Inter({
  variable: "--font-geist-sans",
  subsets: ["latin"],
  display: "swap",
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
  display: "swap",
});

export const metadata: Metadata = {
  title: {
    default: "Conclave — The Control Plane for AI",
    template: "%s | Conclave",
  },
  description:
    "The Control Plane for AI. Intelligently orchestrate specialized AI experts, optimize compute, validate responses, and explain every decision.",
  keywords: ["AI", "LLM", "Ollama", "local AI", "open source AI", "AI orchestration", "control plane"],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={`${inter.variable} ${geistMono.variable}`}>
      <body style={{ margin: 0, padding: 0, backgroundColor: "var(--bg-base)" }}>
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
