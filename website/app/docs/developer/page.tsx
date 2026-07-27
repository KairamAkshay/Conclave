export default function DeveloperGuide() {
  return (
    <div className="space-y-8 prose prose-invert prose-cyan max-w-none">
      <h1 className="text-4xl font-bold tracking-tight">Developer Guide</h1>
      
      <h2>Architecture</h2>
      <p>
        Conclave's core is a FastAPI Python backend, designed for highly asynchronous, parallelized AI inference. The frontend is built using Next.js and TailwindCSS, and the desktop wrapper uses Electron and PyInstaller.
      </p>

      <h2 id="api">API Reference</h2>
      
      <h3>1. System API</h3>
      <p>
        <strong>GET <code>/api/v1/system/health</code></strong><br/>
        Check the status of the local Conclave daemon.
      </p>

      <h3>2. Intelligence Analytics</h3>
      <p>
        <strong>GET <code>/api/v1/analytics/experts</code></strong><br/>
        Retrieves the historical performance data (success rate, average latency, and average token usage) for every AI expert persona ever spawned by the Council Engine.
      </p>

      <h3>3. Providers</h3>
      <p>
        <strong>GET <code>/api/v1/providers/scan</code></strong><br/>
        Triggers an auto-discovery scan for local Ollama instances and verifies the connection to configured cloud providers.
      </p>

      <h2>Extending Conclave</h2>
      <p>
        You can inject your own Expert personas into the Council Engine by defining them in the <code>app.services.council.experts</code> namespace. Ensure your custom expert implements the <code>BaseExpert</code> protocol.
      </p>
    </div>
  );
}
