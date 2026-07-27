export default function DocsOverview() {
  return (
    <div className="space-y-8 prose prose-invert prose-cyan max-w-none">
      <h1 className="text-4xl font-bold tracking-tight">Documentation Overview</h1>
      
      <p className="text-xl text-slate-400">
        Welcome to the official documentation for Conclave, the AI Operating System for Open Models.
      </p>

      <h2>What is Conclave?</h2>
      <p>
        Conclave is an intelligent orchestration layer that sits above your local AI models (via Ollama) and your cloud AI APIs (like OpenAI and Anthropic). Instead of asking a single model a question, Conclave builds a "Council" of AI experts (e.g., a Fact Checker, a Coder, a Devil's Advocate) that debate your prompt and arrive at a synthesized, highly accurate answer.
      </p>

      <h2>Core Concepts</h2>
      <ul>
        <li><strong>The Council Engine</strong>: Orchestrates debates between different AI personas.</li>
        <li><strong>The Smart Router</strong>: Automatically decides if a task is simple enough for a local model, or complex enough to require a cloud model.</li>
        <li><strong>The Intelligence Layer</strong>: Conclave passively learns from past routing decisions and expert performance metrics to become smarter over time, without ever storing your private Chain of Thought.</li>
      </ul>

      <h2>Next Steps</h2>
      <div className="grid sm:grid-cols-2 gap-4 not-prose">
        <a href="/docs/user-guide" className="block p-6 rounded-2xl bg-slate-900 border border-slate-800 hover:border-cyan-500 transition-colors">
          <h3 className="font-bold text-lg mb-2">User Guide</h3>
          <p className="text-slate-400 text-sm">Learn how to install Conclave, connect Ollama, and set up your workspace.</p>
        </a>
        <a href="/docs/developer" className="block p-6 rounded-2xl bg-slate-900 border border-slate-800 hover:border-purple-500 transition-colors">
          <h3 className="font-bold text-lg mb-2">Developer Guide</h3>
          <p className="text-slate-400 text-sm">Integrate with Conclave's REST APIs, access the Intelligence Layer, and build custom experts.</p>
        </a>
      </div>
    </div>
  );
}
