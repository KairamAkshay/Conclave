"use client";

import { useCallback, useEffect, useState } from "react";
import { RefreshCw, Scan } from "lucide-react";
import { hardwareApi, isSuccess } from "@/lib/api";
import type { HardwareScanResponse } from "@/lib/types";
import { CapabilityScorePanel } from "@/components/hardware/CapabilityScore";
import { SystemSpecs } from "@/components/hardware/SystemSpecs";
import { Badge } from "@/components/ui/Badge";

type State =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "success"; data: HardwareScanResponse }
  | { status: "error"; message: string };

export default function HardwarePage() {
  const [state, setState] = useState<State>({ status: "idle" });
  const [scanning, setScanning] = useState(false);

  const loadLatest = useCallback(async () => {
    setState({ status: "loading" });
    const res = await hardwareApi.getLatest();
    if (isSuccess(res)) {
      setState({ status: "success", data: res.data });
    } else {
      setState({ status: "error", message: res.message });
    }
  }, []);

  const runFreshScan = useCallback(async () => {
    setScanning(true);
    const res = await hardwareApi.runScan();
    setScanning(false);
    if (isSuccess(res)) {
      setState({ status: "success", data: res.data });
    } else {
      setState({ status: "error", message: res.message });
    }
  }, []);

  useEffect(() => {
    loadLatest();
  }, [loadLatest]);

  const scanTime =
    state.status === "success"
      ? new Date(state.data.created_at).toLocaleString()
      : null;

  return (
    <div style={{ padding: "28px 28px 40px", maxWidth: 1200, margin: "0 auto" }}>
      {/* Page Header */}
      <div
        style={{
          display: "flex",
          alignItems: "flex-start",
          justifyContent: "space-between",
          marginBottom: 28,
          flexWrap: "wrap",
          gap: 12,
        }}
      >
        <div>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 8,
              marginBottom: 6,
            }}
          >
            <h1
              style={{
                fontSize: 32,
                fontWeight: 300,
                letterSpacing: "-0.04em",
                margin: 0,
                color: "var(--text-primary)",
              }}
            >
              Hardware Scan
            </h1>
            {state.status === "success" && (
              <Badge label="Online" variant="success" dot />
            )}
          </div>
          <p
            style={{
              fontSize: 13,
              color: "var(--text-tertiary)",
              margin: 0,
            }}
          >
            {scanTime
              ? `Last scanned: ${scanTime}`
              : "Detecting your hardware capabilities..."}
          </p>
        </div>

        <div style={{ display: "flex", gap: 8 }}>
          <button
            onClick={runFreshScan}
            disabled={scanning || state.status === "loading"}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 7,
              padding: "8px 16px",
              borderRadius: 8,
              border: "1px solid var(--border-accent)",
              background: "var(--accent-muted)",
              color: "var(--text-accent)",
              fontSize: 13,
              fontWeight: 500,
              cursor: scanning ? "not-allowed" : "pointer",
              opacity: scanning ? 0.6 : 1,
              transition: "all 120ms",
            }}
          >
            <RefreshCw
              size={13}
              strokeWidth={2}
              style={{
                animation: scanning ? "spin 1s linear infinite" : "none",
              }}
            />
            {scanning ? "Scanning..." : "Re-scan"}
          </button>
        </div>
      </div>

      {/* States */}
      {state.status === "loading" && <LoadingState />}
      {state.status === "error" && <ErrorState message={state.message} onRetry={loadLatest} />}
      {state.status === "success" && (
        <div className="stagger" style={{ display: "flex", flexDirection: "column", gap: 24 }}>
          {/* Section: Capability Score */}
          <section>
            <SectionLabel label="AI Capability Score" />
            <CapabilityScorePanel capability={state.data.ai_capability} />
          </section>

          {/* Section: System Specs */}
          <section>
            <SectionLabel label="System Specifications" />
            <SystemSpecs data={state.data} />
          </section>
        </div>
      )}

      {/* Spin keyframe */}
      <style>{`
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
}

function SectionLabel({ label }: { label: string }) {
  return (
    <div
      style={{
        fontSize: 11,
        fontWeight: 500,
        fontFamily: "var(--font-mono)",
        color: "var(--text-tertiary)",
        letterSpacing: "0.1em",
        textTransform: "uppercase",
        marginBottom: 12,
      }}
    >
      {label}
    </div>
  );
}

function LoadingState() {
  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: "80px 0",
        gap: 16,
      }}
    >
      <div
        style={{
          width: 48,
          height: 48,
          borderRadius: "50%",
          border: "3px solid var(--border-default)",
          borderTopColor: "var(--accent)",
          animation: "spin 0.8s linear infinite",
        }}
      />
      <div style={{ textAlign: "center" }}>
        <div style={{ fontSize: 14, fontWeight: 600, color: "var(--text-primary)", marginBottom: 4 }}>
          Scanning Hardware
        </div>
        <div style={{ fontSize: 12, color: "var(--text-tertiary)" }}>
          Detecting CPU, GPU, memory, and Ollama...
        </div>
      </div>
      <style>{`
        @keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }
      `}</style>
    </div>
  );
}

function ErrorState({ message, onRetry }: { message: string; onRetry: () => void }) {
  return (
    <div
      style={{
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "center",
        padding: "80px 0",
        gap: 16,
      }}
    >
      <div
        style={{
          width: 56,
          height: 56,
          borderRadius: 14,
          background: "var(--danger-muted)",
          border: "1px solid rgba(239,68,68,0.2)",
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontSize: 24,
        }}
      >
        ⚠
      </div>
      <div style={{ textAlign: "center" }}>
        <div style={{ fontSize: 14, fontWeight: 600, color: "var(--text-primary)", marginBottom: 6 }}>
          Scan Failed
        </div>
        <div style={{ fontSize: 12, color: "var(--text-tertiary)", maxWidth: 340, lineHeight: 1.6 }}>
          {message}. Make sure the Conclave backend is running on port 8000.
        </div>
      </div>
      <button
        onClick={onRetry}
        style={{
          padding: "8px 20px",
          borderRadius: 8,
          background: "var(--accent)",
          border: "none",
          color: "white",
          fontSize: 13,
          fontWeight: 500,
          cursor: "pointer",
        }}
      >
        Try Again
      </button>
    </div>
  );
}
