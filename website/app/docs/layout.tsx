import Link from 'next/link';

export default function DocsLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 flex">
      {/* Sidebar */}
      <aside className="w-64 border-r border-slate-800 bg-slate-900/50 p-6 flex flex-col gap-8 hidden md:flex">
        <Link href="/" className="font-bold text-xl text-cyan-400">
          Conclave Docs
        </Link>
        <nav className="flex flex-col gap-2 text-sm text-slate-400">
          <Link href="/docs" className="hover:text-white transition-colors">Overview</Link>
          
          <div className="pt-4 font-semibold text-slate-200">Getting Started</div>
          <Link href="/docs/user-guide" className="hover:text-white transition-colors">User Guide</Link>
          
          <div className="pt-4 font-semibold text-slate-200">For Developers</div>
          <Link href="/docs/developer" className="hover:text-white transition-colors">Developer Guide</Link>
          <Link href="/docs/developer#api" className="hover:text-white transition-colors">API Reference</Link>
        </nav>
      </aside>

      {/* Main Content */}
      <main className="flex-1 p-8 md:p-12 lg:p-16 overflow-y-auto">
        <div className="max-w-4xl mx-auto">
          {children}
        </div>
      </main>
    </div>
  );
}
