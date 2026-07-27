"use client";

import { useState } from "react";
import { CheckCircle2, XCircle, Loader2, Eye, EyeOff } from "lucide-react";
import type { ProviderConfig } from "@/lib/types";

interface Props {
  provider: ProviderConfig;
  onSaveKey: (providerId: string, key: string) => Promise<void>;
  onTest: (providerId: string, key?: string) => Promise<{ success: boolean; message: string }>;
}

export function ProviderCard({ provider, onSaveKey, onTest }: Props) {
  const [apiKey, setApiKey] = useState("");
  const [showKey, setShowKey] = useState(false);
  const [isTesting, setIsTesting] = useState(false);
  const [testResult, setTestResult] = useState<{ success: boolean; message: string } | null>(null);

  const providerNames: Record<string, string> = {
    ollama: "Ollama (Local)",
    openai: "OpenAI",
    anthropic: "Anthropic",
    google: "Google Gemini",
    openrouter: "OpenRouter",
  };

  const name = providerNames[provider.provider_id] || provider.provider_id;

  const handleTest = async () => {
    setIsTesting(true);
    setTestResult(null);
    try {
      const res = await onTest(provider.provider_id, apiKey || undefined);
      setTestResult(res);
      // If the test succeeded with a new key, auto-save it
      if (res.success && apiKey) {
        await onSaveKey(provider.provider_id, apiKey);
        setApiKey(""); // Clear local state, it's saved in backend now
      }
    } finally {
      setIsTesting(false);
    }
  };

  const isConfigured = provider.is_configured || testResult?.success;

  return (
    <div style={{
      background: "var(--bg-elevated)",
      border: "1px solid var(--border-subtle)",
      borderRadius: 12,
      padding: 20,
      display: "flex",
      flexDirection: "column",
      gap: 16,
    }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
        <div>
          <h3 style={{
            fontSize: 15,
            fontWeight: 600,
            margin: "0 0 4px",
            color: "var(--text-primary)",
          }}>
            {name}
          </h3>
          <div style={{
            display: "flex",
            alignItems: "center",
            gap: 6,
            fontSize: 12,
          }}>
            {isConfigured ? (
              <>
                <CheckCircle2 size={14} color="var(--success)" />
                <span style={{ color: "var(--success)" }}>Configured</span>
              </>
            ) : (
              <>
                <span style={{
                  width: 8, height: 8, borderRadius: "50%",
                  background: "var(--text-tertiary)", display: "inline-block"
                }} />
                <span style={{ color: "var(--text-tertiary)" }}>Not configured</span>
              </>
            )}
          </div>
        </div>
      </div>

      {provider.provider_id !== "ollama" && (
        <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
          <label style={{ fontSize: 12, fontWeight: 500, color: "var(--text-secondary)" }}>
            API Key
          </label>
          <div style={{ display: "flex", gap: 8 }}>
            <div style={{ position: "relative", flex: 1 }}>
              <input
                type={showKey ? "text" : "password"}
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                placeholder={provider.is_configured ? "•••••••••••••••• (Configured)" : "Enter API Key"}
                style={{
                  width: "100%",
                  background: "var(--bg-overlay)",
                  border: "1px solid var(--border-default)",
                  borderRadius: 6,
                  padding: "8px 36px 8px 12px",
                  color: "var(--text-primary)",
                  fontSize: 13,
                  fontFamily: showKey ? "var(--font-mono)" : "inherit",
                }}
              />
              <button
                type="button"
                onClick={() => setShowKey(!showKey)}
                style={{
                  position: "absolute",
                  right: 8,
                  top: "50%",
                  transform: "translateY(-50%)",
                  background: "none",
                  border: "none",
                  color: "var(--text-tertiary)",
                  cursor: "pointer",
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "center",
                }}
              >
                {showKey ? <EyeOff size={14} /> : <Eye size={14} />}
              </button>
            </div>
            
            <button
              onClick={handleTest}
              disabled={isTesting || (!apiKey && !provider.is_configured)}
              style={{
                background: "var(--bg-hover)",
                border: "1px solid var(--border-strong)",
                color: "var(--text-primary)",
                borderRadius: 6,
                padding: "0 16px",
                fontSize: 13,
                fontWeight: 500,
                cursor: (isTesting || (!apiKey && !provider.is_configured)) ? "default" : "pointer",
                opacity: (isTesting || (!apiKey && !provider.is_configured)) ? 0.5 : 1,
                display: "flex",
                alignItems: "center",
                gap: 6,
              }}
            >
              {isTesting ? <Loader2 size={14} className="animate-spin" /> : "Test"}
            </button>
          </div>
        </div>
      )}
      
      {provider.provider_id === "ollama" && (
        <div style={{ display: "flex", gap: 8 }}>
           <button
              onClick={handleTest}
              disabled={isTesting}
              style={{
                background: "var(--bg-hover)",
                border: "1px solid var(--border-strong)",
                color: "var(--text-primary)",
                borderRadius: 6,
                padding: "8px 16px",
                fontSize: 13,
                fontWeight: 500,
                cursor: isTesting ? "default" : "pointer",
                opacity: isTesting ? 0.5 : 1,
                display: "flex",
                alignItems: "center",
                gap: 6,
              }}
            >
              {isTesting ? <Loader2 size={14} className="animate-spin" /> : "Test Connection"}
            </button>
        </div>
      )}

      {testResult && (
        <div className="fade-in-up" style={{
          padding: "10px 12px",
          borderRadius: 6,
          fontSize: 13,
          background: testResult.success ? "var(--success-muted)" : "var(--danger-muted)",
          border: `1px solid ${testResult.success ? "rgba(34, 197, 94, 0.3)" : "rgba(239, 68, 68, 0.3)"}`,
          color: testResult.success ? "var(--success)" : "var(--danger)",
          display: "flex",
          alignItems: "center",
          gap: 8,
        }}>
          {testResult.success ? <CheckCircle2 size={14} /> : <XCircle size={14} />}
          {testResult.message}
        </div>
      )}
    </div>
  );
}
