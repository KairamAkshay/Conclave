import Link from 'next/link';

export default function PrivacyPage() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 pt-32 px-6">
      <div className="max-w-3xl mx-auto space-y-8 pb-20">
        <h1 className="text-4xl font-extrabold tracking-tight">Privacy Policy</h1>
        
        <div className="prose prose-invert prose-cyan max-w-none">
          <p className="text-xl text-cyan-400 font-medium">Last updated: Today</p>
          
          <h2>1. Local-First by Default</h2>
          <p>
            Conclave is designed as a local-first application. By default, all memory, chain-of-thought processing, and analytics are stored on your local machine using SQLite. Your data does not leave your device unless you explicitly configure a Cloud Provider (e.g., OpenAI, Anthropic).
          </p>

          <h2>2. Chain of Thought (CoT) Isolation</h2>
          <p>
            To protect your privacy, Conclave employs a strict mechanism that isolates and discards the internal deliberations ("Chain of Thought") of our AI experts. Only the final synthesized outcome and metadata (such as latency and success metrics) are persisted to the Intelligence Layer.
          </p>

          <h2>3. Cloud Providers</h2>
          <p>
            If you choose to route tasks to external Cloud Providers, you are subject to their respective privacy policies. Conclave acts only as an orchestrator and does not collect, log, or intercept the contents of these API requests.
          </p>

          <h2>4. Telemetry (Opt-in)</h2>
          <p>
            Conclave includes optional telemetry to help us improve the platform (Module 7). This is <strong>OFF by default</strong>. If enabled, we only collect anonymized performance metrics and hardware statistics.
          </p>
        </div>
        
        <div className="pt-8 border-t border-slate-800">
          <Link href="/" className="text-cyan-500 hover:underline">← Back to Home</Link>
        </div>
      </div>
    </div>
  );
}
