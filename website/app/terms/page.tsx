import Link from 'next/link';

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-50 pt-32 px-6">
      <div className="max-w-3xl mx-auto space-y-8 pb-20">
        <h1 className="text-4xl font-extrabold tracking-tight">Terms of Service</h1>
        
        <div className="prose prose-invert prose-cyan max-w-none">
          <p className="text-xl text-cyan-400 font-medium">Last updated: Today</p>
          
          <h2>1. License</h2>
          <p>
            Conclave is provided under an open-source license. You are free to use, modify, and distribute the software in accordance with the MIT License terms.
          </p>

          <h2>2. No Warranty</h2>
          <p>
            The software is provided "as is", without warranty of any kind, express or implied. We do not guarantee the accuracy, safety, or reliability of the AI models you choose to run through the Conclave operating system.
          </p>

          <h2>3. Liability</h2>
          <p>
            In no event shall the authors or copyright holders be liable for any claim, damages, or other liability arising from, out of, or in connection with the software or the use or other dealings in the software.
          </p>

          <h2>4. Third-Party Services</h2>
          <p>
            Conclave connects to third-party services (like OpenAI, Anthropic, or Hugging Face). Your use of these services through Conclave is subject to their respective terms and conditions.
          </p>
        </div>
        
        <div className="pt-8 border-t border-slate-800">
          <Link href="/" className="text-cyan-500 hover:underline">← Back to Home</Link>
        </div>
      </div>
    </div>
  );
}
