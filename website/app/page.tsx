import Link from 'next/link';
import { Terminal, Shield, Cpu, Zap, Download } from 'lucide-react';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 selection:bg-cyan-500/30">
      {/* Navbar */}
      <nav className="fixed top-0 w-full border-b border-slate-800 bg-slate-950/80 backdrop-blur-md z-50">
        <div className="max-w-7xl mx-auto px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Cpu className="w-6 h-6 text-cyan-400" />
            <span className="text-xl font-bold bg-clip-text text-transparent bg-gradient-to-r from-cyan-400 to-blue-500">
              Conclave
            </span>
          </div>
          <div className="flex items-center gap-6 text-sm font-medium">
            <Link href="/docs" className="text-slate-300 hover:text-white transition-colors">Documentation</Link>
            <Link href="/privacy" className="text-slate-300 hover:text-white transition-colors">Privacy</Link>
            <Link href="/terms" className="text-slate-300 hover:text-white transition-colors">Terms</Link>
            <Link href="/download" className="bg-cyan-500 hover:bg-cyan-400 text-slate-950 px-4 py-2 rounded-full transition-all">
              Download
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <main className="pt-32 pb-20 px-6">
        <div className="max-w-7xl mx-auto text-center space-y-8">
          <div className="inline-block animate-pulse rounded-full bg-cyan-500/10 px-3 py-1 text-sm text-cyan-400 ring-1 ring-cyan-500/20 mb-4">
            Version 1.0 is here
          </div>
          <h1 className="text-5xl md:text-7xl font-extrabold tracking-tight">
            The AI Operating System <br />
            <span className="text-transparent bg-clip-text bg-gradient-to-r from-cyan-400 to-blue-600">
              for Open Models.
            </span>
          </h1>
          <p className="max-w-2xl mx-auto text-lg md:text-xl text-slate-400">
            Conclave is a local-first platform that intelligently orchestrates debates between multiple AI models to solve complex tasks. 
            Zero cloud lock-in. Absolute privacy.
          </p>
          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
            <Link href="/download" className="flex items-center gap-2 bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold px-8 py-4 rounded-full transition-all hover:scale-105 active:scale-95">
              <Download className="w-5 h-5" />
              Download Conclave
            </Link>
            <Link href="/docs" className="flex items-center gap-2 bg-slate-800 hover:bg-slate-700 text-white font-medium px-8 py-4 rounded-full transition-all border border-slate-700">
              <Terminal className="w-5 h-5" />
              Read the Docs
            </Link>
          </div>
        </div>

        {/* Feature Grid */}
        <div className="max-w-7xl mx-auto grid md:grid-cols-3 gap-8 pt-32">
          <div className="p-6 rounded-3xl bg-slate-900 border border-slate-800 hover:border-cyan-500/50 transition-colors group">
            <div className="w-12 h-12 bg-cyan-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <Cpu className="w-6 h-6 text-cyan-400" />
            </div>
            <h3 className="text-xl font-bold mb-3">Model Agnostic</h3>
            <p className="text-slate-400 leading-relaxed">
              Plug in local models via Ollama or cloud models via API. Conclave seamlessly orchestrates them in a unified council.
            </p>
          </div>

          <div className="p-6 rounded-3xl bg-slate-900 border border-slate-800 hover:border-purple-500/50 transition-colors group">
            <div className="w-12 h-12 bg-purple-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <Zap className="w-6 h-6 text-purple-400" />
            </div>
            <h3 className="text-xl font-bold mb-3">Council Engine</h3>
            <p className="text-slate-400 leading-relaxed">
              Don't rely on one model. Conclave creates expert personas (Fact Checker, Devil's Advocate) to debate and arrive at the optimal solution.
            </p>
          </div>

          <div className="p-6 rounded-3xl bg-slate-900 border border-slate-800 hover:border-emerald-500/50 transition-colors group">
            <div className="w-12 h-12 bg-emerald-500/10 rounded-2xl flex items-center justify-center mb-6 group-hover:scale-110 transition-transform">
              <Shield className="w-6 h-6 text-emerald-400" />
            </div>
            <h3 className="text-xl font-bold mb-3">Absolute Privacy</h3>
            <p className="text-slate-400 leading-relaxed">
              By default, everything runs locally on your machine. Memory, analytics, and chain-of-thought never leave your device.
            </p>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-800 py-12 text-center text-slate-500">
        <p>© {new Date().getFullYear()} Conclave. The AI Operating System.</p>
      </footer>
    </div>
  );
}
