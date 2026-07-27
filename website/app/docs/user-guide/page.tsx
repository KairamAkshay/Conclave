export default function UserGuide() {
  return (
    <div className="space-y-8 prose prose-invert prose-cyan max-w-none">
      <h1 className="text-4xl font-bold tracking-tight">User Guide</h1>
      
      <h2>Installation</h2>
      <p>
        Getting started with Conclave is easy. Simply navigate to our <a href="/download">Download page</a> and grab the installer for your platform.
      </p>

      <h3>1. Connecting Local Models (Ollama)</h3>
      <p>
        Conclave works best when it can leverage your local hardware for privacy and speed.
        Ensure you have <a href="https://ollama.com" target="_blank" rel="noreferrer">Ollama</a> installed and running on your machine.
        Go to the <strong>Settings &gt; Providers</strong> tab in Conclave and verify that the Ollama connection is marked as "Active".
      </p>

      <h3>2. Adding Cloud Providers</h3>
      <p>
        For highly complex tasks, Conclave's Smart Router might decide that local models aren't powerful enough. You can add your API keys for OpenAI, Anthropic, or Google Gemini in the <strong>Providers</strong> settings.
      </p>

      <h2>Running a Council</h2>
      <p>
        Once you've configured your providers, go to your <strong>Workspace</strong> and type a prompt. 
        Instead of answering immediately, Conclave will spin up a Council of Experts. You will see them debating your prompt in real-time. Once they reach a consensus, the Final Judge will synthesize the answer for you!
      </p>
    </div>
  );
}
