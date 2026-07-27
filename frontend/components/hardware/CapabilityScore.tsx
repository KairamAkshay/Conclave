"use client";

import { ArrowUpRight, CheckCircle, ChevronRight, TrendingUp } from "lucide-react";
import type { AICapabilityInfo } from "@/lib/types";
import { ScoreRing } from "@/components/ui/ScoreRing";
import { Badge } from "@/components/ui/Badge";

interface CapabilityScoreProps {
  capability: AICapabilityInfo;
}

const TIER_BADGE: Record<string, "warning" | "success" | "accent" | "danger" | "default" | "info"> = {
  minimal: "danger",
  basic: "warning",
  capable: "success",
  powerful: "accent",
  extreme: "info",
};

export function CapabilityScorePanel({ capability }: CapabilityScoreProps) {
  const { score, tier, tier_label, description, score_breakdown, upgrade_suggestions,
    recommended_models, recommended_model_size, can_run_vision, can_run_function_calling, can_run_coding } = capability;

  const totalPossible = 100;

  return (
    <div
      style={{
        display: "flex",
        gap: 24,
        flexWrap: "wrap",
      }}
    >
      {/* Left — Score Ring */}
      <div
        style={{
          background: "var(--bg-elevated)",
          border: "1px solid var(--border-accent)",
          borderRadius: 16,
          padding: 28,
          display: "flex",
          flexDirection: "column",
          alignItems: "center",
          gap: 20,
          minWidth: 260,
          flex: "0 0 260px",
          position: "relative",
          overflow: "hidden",
        }}
        className="glow-accent"
      >
        {/* Background gradient blob */}
        <div
          style={{
            position: "absolute",
            top: -40,
            right: -40,
            width: 140,
            height: 140,
            borderRadius: "50%",
            background: "radial-gradient(circle, rgba(99,102,241,0.12) 0%, transparent 70%)",
            pointerEvents: "none",
          }}
        />

        <div style={{ textAlign: "center" }}>
          <div style={{ fontSize: 12, fontWeight: 600, color: "var(--text-tertiary)", letterSpacing: "0.08em", textTransform: "uppercase", marginBottom: 4 }}>
            AI Capability Score
          </div>
          <Badge label={tier_label} variant={TIER_BADGE[tier] ?? "default"} dot size="md" />
        </div>

        <ScoreRing score={score} size={170} strokeWidth={12} label="/ 100" />

        <div
          style={{
            fontSize: 12,
            color: "var(--text-tertiary)",
            textAlign: "center",
            lineHeight: 1.6,
            maxWidth: 200,
          }}
        >
          {description}
        </div>
      </div>

      {/* Right — Details */}
      <div style={{ flex: 1, display: "flex", flexDirection: "column", gap: 12, minWidth: 280 }}>

        {/* Score Breakdown */}
        <div
          style={{
            background: "var(--bg-elevated)",
            border: "1px solid var(--border-default)",
            borderRadius: 12,
            padding: 18,
          }}
        >
          <div style={{ fontSize: 12, fontWeight: 600, color: "var(--text-primary)", marginBottom: 14 }}>
            Score Breakdown
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {Object.entries(score_breakdown).map(([key, val]) => {
              const maxMap: Record<string, number> = {
                RAM: 25, CPU: 20, "GPU Presence": 10, "GPU VRAM": 35, Ollama: 10,
              };
              const max = maxMap[key] ?? 25;
              const pct = (val / max) * 100;

              return (
                <div key={key}>
                  <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 4 }}>
                    <span style={{ fontSize: 11, color: "var(--text-secondary)" }}>{key}</span>
                    <span style={{ fontSize: 11, fontWeight: 600, color: "var(--text-primary)", fontFamily: "var(--font-mono)" }}>
                      {val} / {max}
                    </span>
                  </div>
                  <div style={{ height: 4, borderRadius: 2, background: "var(--bg-overlay)", overflow: "hidden" }}>
                    <div
                      style={{
                        height: "100%",
                        width: `${pct}%`,
                        borderRadius: 2,
                        background: pct >= 80 ? "var(--success)" : pct >= 50 ? "var(--accent)" : pct >= 25 ? "var(--warning)" : "var(--danger)",
                        transition: "width 1s cubic-bezier(0.4, 0, 0.2, 1)",
                      }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Capabilities */}
        <div
          style={{
            background: "var(--bg-elevated)",
            border: "1px solid var(--border-default)",
            borderRadius: 12,
            padding: 18,
          }}
        >
          <div style={{ fontSize: 12, fontWeight: 600, color: "var(--text-primary)", marginBottom: 12 }}>
            Capabilities
          </div>
          <div style={{ display: "flex", flexWrap: "wrap", gap: 8 }}>
            <CapabilityChip label="Vision Models" enabled={can_run_vision} />
            <CapabilityChip label="Function Calling" enabled={can_run_function_calling} />
            <CapabilityChip label="Code Generation" enabled={can_run_coding} />
            <CapabilityChip label={`Up to ${recommended_model_size}`} enabled />
          </div>
        </div>

        {/* Recommended Models */}
        <div
          style={{
            background: "var(--bg-elevated)",
            border: "1px solid var(--border-default)",
            borderRadius: 12,
            padding: 18,
          }}
        >
          <div style={{ fontSize: 12, fontWeight: 600, color: "var(--text-primary)", marginBottom: 12 }}>
            Recommended Models
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 6 }}>
            {recommended_models.map((m) => (
              <div
                key={m}
                style={{
                  display: "flex",
                  alignItems: "center",
                  justifyContent: "space-between",
                  padding: "7px 10px",
                  borderRadius: 7,
                  background: "var(--bg-overlay)",
                  border: "1px solid var(--border-subtle)",
                }}
              >
                <span style={{ fontSize: 12, fontWeight: 500, color: "var(--text-secondary)", fontFamily: "var(--font-mono)" }}>
                  {m}
                </span>
                <ArrowUpRight size={12} color="var(--text-tertiary)" />
              </div>
            ))}
          </div>
        </div>

        {/* Upgrade suggestions */}
        {upgrade_suggestions.length > 0 && (
          <div
            style={{
              background: "var(--warning-muted)",
              border: "1px solid rgba(245,158,11,0.2)",
              borderRadius: 12,
              padding: 18,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 10 }}>
              <TrendingUp size={13} color="var(--warning)" />
              <span style={{ fontSize: 12, fontWeight: 600, color: "var(--warning)" }}>
                Upgrade Suggestions
              </span>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
              {upgrade_suggestions.map((s, i) => (
                <div key={i} style={{ display: "flex", gap: 8 }}>
                  <ChevronRight size={12} color="var(--warning)" style={{ flexShrink: 0, marginTop: 2 }} />
                  <span style={{ fontSize: 11, color: "var(--text-secondary)", lineHeight: 1.6 }}>
                    {s}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

function CapabilityChip({ label, enabled }: { label: string; enabled: boolean }) {
  return (
    <div
      style={{
        display: "flex",
        alignItems: "center",
        gap: 5,
        padding: "4px 10px",
        borderRadius: 999,
        background: enabled ? "var(--success-muted)" : "var(--bg-overlay)",
        border: `1px solid ${enabled ? "rgba(34,197,94,0.2)" : "var(--border-subtle)"}`,
      }}
    >
      <CheckCircle
        size={11}
        color={enabled ? "var(--success)" : "var(--text-tertiary)"}
        strokeWidth={2.5}
      />
      <span
        style={{
          fontSize: 11,
          fontWeight: 500,
          color: enabled ? "var(--success)" : "var(--text-tertiary)",
        }}
      >
        {label}
      </span>
    </div>
  );
}
