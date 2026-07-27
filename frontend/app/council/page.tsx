"use client";

import { useState } from "react";
import { Send, Sparkles, Scale, Users, ShieldAlert, Cpu } from "lucide-react";
import { councilApi, isSuccess } from "@/lib/api";
import type { DeliberationResponse } from "@/lib/types";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { CouncilTimeline } from "@/components/council/CouncilTimeline";

export default function CouncilPage() {
  const [query, setQuery] = useState("");
  const [isDeliberating, setIsDeliberating] = useState(false);
  const [result, setResult] = useState<DeliberationResponse | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;

    setIsDeliberating(true);
    setResult(null);
    setError(null);

    const res = await councilApi.deliberate(query);
    
    setIsDeliberating(false);
    
    console.log("==================================================");
    console.log("Frontend received API response:", res);
    if (isSuccess(res)) {
      const finalRes = res.data.response || res.data.synthesizer_output || res.data.judge?.synthesis;
      console.log("Setting result state with final response value:", finalRes);
      setResult(res.data);
    } else {
      console.error("Deliberation failed error:", res.message);
      setError(res.message);
    }
    console.log("==================================================");
  };

  const finalResponseText = result?.response || result?.synthesizer_output || result?.judge?.synthesis;

  return (
    <div style={{ padding: "28px 28px 40px", maxWidth: 1200, margin: "0 auto", height: "100%", display: "flex", flexDirection: "column" }}>
      {/* Header */}
      <div style={{ marginBottom: 24, flexShrink: 0 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 10, marginBottom: 8 }}>
          <Users size={20} color="var(--accent)" />
          <h1 style={{ fontSize: 24, fontWeight: 700, letterSpacing: "-0.03em", margin: 0, color: "var(--text-primary)" }}>
            AI Council
          </h1>
        </div>
        <p style={{ fontSize: 13, color: "var(--text-tertiary)", margin: 0, maxWidth: 600 }}>
          Submit a complex task. The Planner will decompose it, specialized Experts will reason through it, 
          the Devil's Advocate will critique it, and the Judge will synthesize the final answer.
        </p>
      </div>

      {/* Main Content Area */}
      <div style={{ display: "flex", gap: 24, flex: 1, minHeight: 0 }}>
        
        {/* Left Column - Input and Final Output */}
        <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 16, minHeight: 0 }}>
          
          {/* Query Input */}
          <Card padding={16} style={{ flexShrink: 0 }}>
            <form onSubmit={handleSubmit} style={{ display: "flex", gap: 12 }}>
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="Describe a complex task, coding problem, or research question..."
                disabled={isDeliberating}
                style={{
                  flex: 1,
                  background: "var(--bg-overlay)",
                  border: "1px solid var(--border-default)",
                  borderRadius: 8,
                  padding: "10px 14px",
                  color: "var(--text-primary)",
                  fontSize: 14,
                  outline: "none",
                }}
              />
              <button
                type="submit"
                disabled={isDeliberating || !query.trim()}
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 8,
                  background: "var(--accent)",
                  color: "white",
                  border: "none",
                  borderRadius: 8,
                  padding: "0 20px",
                  fontSize: 14,
                  fontWeight: 500,
                  cursor: isDeliberating || !query.trim() ? "not-allowed" : "pointer",
                  opacity: isDeliberating || !query.trim() ? 0.5 : 1,
                }}
              >
                {isDeliberating ? (
                  <>
                    <div className="pulse-dot" style={{ width: 6, height: 6, borderRadius: "50%", background: "white" }} />
                    Deliberating...
                  </>
                ) : (
                  <>
                    <Send size={16} />
                    Submit
                  </>
                )}
              </button>
            </form>
          </Card>

          {/* Results Area */}
          <div style={{ flex: 1, overflowY: "auto", display: "flex", flexDirection: "column", gap: 16, paddingRight: 8 }}>
            
            {error && (
              <div style={{ padding: 16, borderRadius: 8, background: "var(--danger-muted)", border: "1px solid rgba(239,68,68,0.2)", color: "var(--danger)", fontSize: 13 }}>
                <strong>Deliberation Failed:</strong> {error}
              </div>
            )}

            {!result && !isDeliberating && !error && (
              <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "var(--text-tertiary)", opacity: 0.5 }}>
                <Sparkles size={48} strokeWidth={1} style={{ marginBottom: 16 }} />
                <p style={{ fontSize: 14 }}>Awaiting instructions.</p>
              </div>
            )}

            {/* Final Response Output Card */}
            {finalResponseText && (
              <Card padding="0" style={{ border: "1px solid var(--accent)", overflow: "hidden" }}>
                <div style={{ background: "var(--accent-muted)", padding: "12px 20px", borderBottom: "1px solid var(--border-accent)", display: "flex", alignItems: "center", justifyContent: "space-between" }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <Scale size={16} color="var(--accent)" />
                    <span style={{ fontSize: 13, fontWeight: 600, color: "var(--text-primary)" }}>
                      {result?.judge ? "Final Judgment" : "Final Response"}
                    </span>
                  </div>
                  <div style={{ display: "flex", gap: 8, alignItems: "center" }}>
                    {result?.pipeline_mode && (
                      <Badge label={`Mode: ${result.pipeline_mode.toUpperCase()}`} variant="accent" />
                    )}
                    {result?.judge && (
                      <>
                        {result.judge.consensus ? (
                          <Badge label="Consensus Reached" variant="success" dot />
                        ) : (
                          <Badge label="Disputed Synthesis" variant="warning" dot />
                        )}
                        <Badge label={`Confidence: ${(result.judge.confidence * 100).toFixed(0)}%`} variant={result.judge.confidence > 0.7 ? "success" : "warning"} />
                      </>
                    )}
                  </div>
                </div>
                <div style={{ padding: 20 }}>
                  <div style={{ fontSize: 14, color: "var(--text-primary)", lineHeight: 1.6, whiteSpace: "pre-wrap", marginBottom: result?.judge ? 20 : 0 }}>
                    {finalResponseText}
                  </div>
                  
                  {result?.judge && (
                    <div style={{ padding: 12, borderRadius: 8, background: "var(--bg-overlay)", border: "1px solid var(--border-default)" }}>
                      <div style={{ fontSize: 11, fontWeight: 600, color: "var(--text-tertiary)", textTransform: "uppercase", marginBottom: 4 }}>Judge's Reasoning</div>
                      <div style={{ fontSize: 12, color: "var(--text-secondary)" }}>{result.judge.reasoning}</div>
                    </div>
                  )}
                </div>
              </Card>
            )}

            {/* Expert & DA Responses */}
            {result?.expert_turns && result.expert_turns.length > 0 && (
              <>
                <div style={{ fontSize: 13, fontWeight: 600, color: "var(--text-primary)", marginTop: 8 }}>
                  Council Deliberations
                </div>
                
                {result.expert_turns.map((turn, i) => (
                  <Card key={i} padding={20}>
                    <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 12 }}>
                      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                        <div style={{ width: 24, height: 24, borderRadius: 6, background: "var(--bg-overlay)", display: "flex", alignItems: "center", justifyContent: "center" }}>
                          <Cpu size={12} color="var(--text-secondary)" />
                        </div>
                        <span style={{ fontSize: 13, fontWeight: 600, color: "var(--text-primary)" }}>{turn.display_name}</span>
                      </div>
                      <Badge label={turn.model_used} variant="default" size="sm" />
                    </div>
                    
                    {turn.error ? (
                      <div style={{ color: "var(--danger)", fontSize: 13 }}>Failed: {turn.error}</div>
                    ) : (
                      <div style={{ fontSize: 13, color: "var(--text-secondary)", lineHeight: 1.5, whiteSpace: "pre-wrap" }}>
                        {turn.content}
                      </div>
                    )}
                  </Card>
                ))}
              </>
            )}
            
            {result?.devils_advocate && !result.devils_advocate.error && (
              <Card padding={20} style={{ border: "1px solid var(--danger-muted)" }}>
                <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 12 }}>
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <div style={{ width: 24, height: 24, borderRadius: 6, background: "var(--danger-muted)", display: "flex", alignItems: "center", justifyContent: "center" }}>
                      <ShieldAlert size={12} color="var(--danger)" />
                    </div>
                    <span style={{ fontSize: 13, fontWeight: 600, color: "var(--danger)" }}>Devil's Advocate</span>
                  </div>
                  <Badge label={result.devils_advocate.verdict.replace(/_/g, " ")} variant="danger" size="sm" />
                </div>
                <div style={{ fontSize: 13, color: "var(--text-secondary)", lineHeight: 1.5, whiteSpace: "pre-wrap" }}>
                  {result.devils_advocate.content}
                </div>
              </Card>
            )}

          </div>
        </div>

        {/* Right Column - Explainability / Timeline */}
        <div style={{ width: 320, flexShrink: 0, display: "flex", flexDirection: "column", gap: 16, overflowY: "auto", paddingRight: 4 }}>
          
          {isDeliberating && (
             <div style={{ padding: 16, borderRadius: 12, background: "var(--accent-muted)", border: "1px solid var(--border-accent)", display: "flex", alignItems: "center", gap: 12 }}>
               <div className="pulse-dot" style={{ width: 8, height: 8, borderRadius: "50%", background: "var(--accent)" }} />
               <span style={{ fontSize: 13, fontWeight: 500, color: "var(--text-accent)" }}>Council is deliberating...</span>
             </div>
          )}
          
          {(result?.timeline || isDeliberating) && (
            <CouncilTimeline 
              events={result?.timeline || [{ stage: "started", summary: "Request sent to Council", duration_ms: 0, timestamp: new Date().toISOString() }]} 
              isComplete={!!result} 
            />
          )}

          {result?.plan && (
            <Card padding={16}>
              <div style={{ fontSize: 12, fontWeight: 600, color: "var(--text-primary)", marginBottom: 12 }}>
                Task Plan
              </div>
              <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span style={{ fontSize: 12, color: "var(--text-tertiary)" }}>Type</span>
                  <span style={{ fontSize: 12, color: "var(--text-secondary)", textTransform: "capitalize" }}>{result.plan.task_type}</span>
                </div>
                <div style={{ display: "flex", justifyContent: "space-between" }}>
                  <span style={{ fontSize: 12, color: "var(--text-tertiary)" }}>Complexity</span>
                  <span style={{ fontSize: 12, color: "var(--text-secondary)", textTransform: "capitalize" }}>{result.plan.complexity}</span>
                </div>
                <div>
                  <div style={{ fontSize: 12, color: "var(--text-tertiary)", marginBottom: 4 }}>Experts Activated</div>
                  <div style={{ display: "flex", flexWrap: "wrap", gap: 4 }}>
                    {result.plan.selected_experts.map((e, i) => (
                      <Badge key={i} label={e.replace("_", " ")} variant="accent" size="sm" />
                    ))}
                  </div>
                </div>
              </div>
            </Card>
          )}

          {result && (
            <Card padding={16}>
               <div style={{ fontSize: 12, fontWeight: 600, color: "var(--text-primary)", marginBottom: 12 }}>
                Performance
              </div>
              <div style={{ display: "flex", justifyContent: "space-between" }}>
                <span style={{ fontSize: 12, color: "var(--text-tertiary)" }}>Total Latency</span>
                <span style={{ fontSize: 12, color: "var(--text-secondary)", fontFamily: "var(--font-mono)" }}>
                  {(result.total_duration_ms / 1000).toFixed(2)}s
                </span>
              </div>
            </Card>
          )}

        </div>
      </div>
    </div>
  );
}
