import Link from 'next/link';
import { Download, Monitor, Apple, Terminal } from 'lucide-react';

export default function DownloadPage() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 pt-32 px-6">
      <div className="max-w-4xl mx-auto space-y-12">
        <div className="text-center space-y-4">
          <h1 className="text-4xl md:text-5xl font-extrabold tracking-tight">Download Conclave</h1>
          <p className="text-xl text-slate-400">Get the AI Operating System for your desktop.</p>
        </div>

        <div className="grid md:grid-cols-3 gap-6">
          {/* Windows */}
          <div className="p-8 rounded-3xl bg-slate-900 border border-slate-800 flex flex-col items-center text-center hover:border-cyan-500/50 transition-colors">
            <Monitor className="w-12 h-12 text-blue-400 mb-6" />
            <h2 className="text-2xl font-bold mb-2">Windows</h2>
            <p className="text-slate-400 mb-8">Windows 10 / 11</p>
            <button className="mt-auto w-full bg-cyan-500 hover:bg-cyan-400 text-slate-950 font-bold py-3 rounded-xl flex justify-center items-center gap-2 transition-all">
              <Download className="w-4 h-4" /> Download .exe
            </button>
          </div>

          {/* macOS */}
          <div className="p-8 rounded-3xl bg-slate-900 border border-slate-800 flex flex-col items-center text-center hover:border-cyan-500/50 transition-colors">
            <Apple className="w-12 h-12 text-slate-300 mb-6" />
            <h2 className="text-2xl font-bold mb-2">macOS</h2>
            <p className="text-slate-400 mb-8">Apple Silicon & Intel</p>
            <button className="mt-auto w-full bg-slate-800 hover:bg-slate-700 text-white font-bold py-3 rounded-xl flex justify-center items-center gap-2 transition-all">
              <Download className="w-4 h-4" /> Download .dmg
            </button>
          </div>

          {/* Linux */}
          <div className="p-8 rounded-3xl bg-slate-900 border border-slate-800 flex flex-col items-center text-center hover:border-cyan-500/50 transition-colors">
            <Terminal className="w-12 h-12 text-orange-400 mb-6" />
            <h2 className="text-2xl font-bold mb-2">Linux</h2>
            <p className="text-slate-400 mb-8">Ubuntu, Debian, Fedora</p>
            <button className="mt-auto w-full bg-slate-800 hover:bg-slate-700 text-white font-bold py-3 rounded-xl flex justify-center items-center gap-2 transition-all">
              <Download className="w-4 h-4" /> Download .AppImage
            </button>
          </div>
        </div>
        
        <div className="text-center pt-8">
          <Link href="/" className="text-cyan-500 hover:underline">← Back to Home</Link>
        </div>
      </div>
    </div>
  );
}
