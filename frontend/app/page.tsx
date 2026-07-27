"use client";

import { useEffect, useState } from "react";
import {
  BarChart3,
  Cpu,
  Package,
  Users,
  Zap,
  ArrowRight,
  Activity,
} from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import Link from "next/link";
import { hardwareApi, modelsApi, API_BASE, isSuccess } from "@/lib/api";
import type { HardwareScanResponse, OllamaModel } from "@/lib/types";

interface StatCardProps {
  label: string;
  value: string;
  sub: string;
  icon: React.ElementType;
  iconColor: string;
  badge?: { label: string; variant: "success" | "warning" | "danger" | "accent" | "default" | "info" };
  href?: string;
}

function StatCard({ label, value, sub, icon: Icon, iconColor, badge, href }: StatCardProps) {
  const content = (
    <Card hoverable style={{ position: "relative", overflow: "hidden", background: "var(--bg-surface)" }}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 14 }}>
        <div
          style={{
            width: 32,
            height: 32,
            borderRadius: 8,
            border: "1px solid var(--border-default)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            background: "var(--bg-base)"
          }}
        >
          <Icon size={16} color="var(--text-secondary)" strokeWidth={1.5} />
        </div>
        {badge && <Badge label={badge.label} variant={badge.variant} />}
      </div>
      <div style={{ fontSize: 32, fontWeight: 300, color: "var(--text-primary)", letterSpacing: "-0.04em", lineHeight: 1 }}>
        {value}
      </div>
      <div style={{ fontSize: 13, fontWeight: 500, color: "var(--text-primary)", marginTop: 8 }}>{label}</div>
      <div style={{ fontSize: 11, color: "var(--text-tertiary)", marginTop: 4, fontFamily: "var(--font-mono)" }}>{sub}</div>
    </Card>
  );

  if (href) {
    return <Link href={href} style={{ textDecoration: "none", display: "block" }}>{content}</Link>;
  }
  return content;
}

interface QuickActionProps {
  label: string;
  description: string;
  icon: React.ElementType;
  href: string;
  iconColor: string;
  soon?: boolean;
}

function QuickAction({ label, description, icon: Icon, href, iconColor, soon }: QuickActionProps) {
  return (
    <Link
      href={soon ? "#" : href}
      style={{ textDecoration: "none" }}
    >
      <Card
          hoverable
          style={{
            display: "flex",
            alignItems: "center",
            gap: 14,
            opacity: soon ? 0.5 : 1,
            cursor: soon ? "default" : "pointer",
          }}
          padding="14px 16px"
        >
          <div
            style={{
              width: 40,
              height: 40,
              borderRadius: 10,
              border: "1px solid var(--border-default)",
              background: "var(--bg-base)",
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              flexShrink: 0,
            }}
          >
            <Icon size={18} color="var(--text-primary)" strokeWidth={1.5} />
          </div>
          <div style={{ flex: 1 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 2 }}>
              <span style={{ fontSize: 14, fontWeight: 500, color: "var(--text-primary)" }}>{label}</span>
              {soon && <Badge label="Coming Soon" variant="default" size="sm" />}
            </div>
            <div style={{ fontSize: 12, color: "var(--text-secondary)", lineHeight: 1.5 }}>{description}</div>
          </div>
          {!soon && <ArrowRight size={16} color="var(--border-strong)" />}
        </Card>
      </Link>
  );
}

export default function DashboardPage() {
  const [hardware, setHardware] = useState<HardwareScanResponse | null>(null);
  const [models, setModels] = useState<OllamaModel[] | null>(null);
  const [ollamaOk, setOllamaOk] = useState<boolean>(false);

  useEffect(() => {
    hardwareApi.getLatest().then(res => {
      if (isSuccess(res)) {
        setHardware(res.data);
      }
    });

    modelsApi.getInstalled().then(res => {
      if (isSuccess(res)) {
        setModels(res.data);
        setOllamaOk(true);
      } else {
        setOllamaOk(false);
        setModels([]);
      }
    });
  }, []);

  const capabilityScore = hardware ? Math.round(hardware.ai_capability.score).toString() : "—";
  const capabilityTier = hardware ? hardware.ai_capability.tier : "Unknown";
  
  let capBadgeVariant: "success" | "warning" | "danger" | "accent" | "default" | "info" = "default";
  if (capabilityTier === "capable") capBadgeVariant = "success";
  else if (capabilityTier === "basic") capBadgeVariant = "warning";
  else if (capabilityTier === "minimal") capBadgeVariant = "danger";

  return (
    <div
      className="stagger"
      style={{ padding: "28px 28px 40px", maxWidth: 1200, margin: "0 auto" }}
    >
      {/* Hero Header */}
      <div style={{ marginBottom: 48, marginTop: 16 }}>
        <h1
          style={{
            fontSize: 42,
            fontWeight: 300,
            letterSpacing: "-0.04em",
            lineHeight: 1.1,
            margin: 0,
            color: "var(--text-primary)",
          }}
        >
          Mission Control
        </h1>
        <p style={{ fontSize: 16, color: "var(--text-secondary)", marginTop: 12, maxWidth: 540 }}>
          The Control Plane for AI. Dynamically allocating intelligence to produce the highest-quality response.
        </p>
      </div>

      {/* Stat Cards */}
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
          gap: 12,
          marginBottom: 28,
        }}
      >
        <StatCard
          label="AI Capability"
          value={capabilityScore}
          sub="Run hardware scan to refresh"
          icon={Activity}
          iconColor="#6366f1"
          badge={{ label: capabilityTier.charAt(0).toUpperCase() + capabilityTier.slice(1), variant: capBadgeVariant }}
          href="/hardware"
        />
        <StatCard
          label="Models Available"
          value={models ? models.length.toString() : "—"}
          sub={ollamaOk ? "Ollama connected" : "Ollama not detected"}
          icon={Package}
          iconColor="#22c55e"
          badge={{ label: ollamaOk ? "Online" : "Offline", variant: ollamaOk ? "success" : "danger" }}
          href="/models"
        />
        <StatCard
          label="AI Council"
          value="—"
          sub="Council engine coming soon"
          icon={Users}
          iconColor="#8b5cf6"
          badge={{ label: "Soon", variant: "default" }}
        />
        <StatCard
          label="Benchmarks"
          value="—"
          sub="Benchmark center coming soon"
          icon={BarChart3}
          iconColor="#f59e0b"
          badge={{ label: "Soon", variant: "default" }}
        />
      </div>

      {/* Two Column */}
      <div style={{ display: "grid", gridTemplateColumns: "1fr 340px", gap: 16, alignItems: "start" }}>
        {/* Quick Actions */}
        <div>
          <div style={{ fontSize: 11, fontWeight: 500, fontFamily: "var(--font-mono)", color: "var(--text-tertiary)", letterSpacing: "0.1em", textTransform: "uppercase", marginBottom: 16 }}>
            Quick Actions
          </div>
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <QuickAction
              label="Scan Hardware"
              description="Detect your CPU, GPU, RAM and compute your AI Capability Score"
              icon={Cpu}
              href="/hardware"
              iconColor="#6366f1"
            />
            <QuickAction
              label="Install Models"
              description="Download local AI models based on your capability score"
              icon={Package}
              href="/models"
              iconColor="#10b981"
            />
            <QuickAction
              label="Start AI Council"
              description="Route your task to specialized AI experts for multi-model reasoning"
              icon={Users}
              href="/council"
              iconColor="#8b5cf6"
            />
            <QuickAction
              label="Run Benchmarks"
              description="Measure tokens/sec, latency, and VRAM usage across all installed models"
              icon={BarChart3}
              href="/benchmarks"
              iconColor="#f59e0b"
              soon
            />
          </div>
        </div>

        {/* System Panel */}
        <div>
          <div style={{ fontSize: 11, fontWeight: 500, fontFamily: "var(--font-mono)", color: "var(--text-tertiary)", letterSpacing: "0.1em", textTransform: "uppercase", marginBottom: 16 }}>
            System Status
          </div>
          <Card>
            <div style={{ display: "flex", flexDirection: "column", gap: 0 }}>
              {[
                { label: "Conclave API", status: "ok", detail: API_BASE.replace(/^https?:\/\//, '') },
                { label: "Database", status: "ok", detail: "SQLite (dev)" },
                { label: "Ollama", status: ollamaOk ? "ok" : "offline", detail: ollamaOk ? "Connected" : "Not detected" },
                { label: "Redis", status: "disabled", detail: "Optional" },
              ].map((s, i) => (
                <div
                  key={s.label}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    padding: "10px 0",
                    borderBottom: i < 3 ? "1px solid var(--border-subtle)" : "none",
                  }}
                >
                  <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
                    <div
                      style={{
                        width: 6,
                        height: 6,
                        borderRadius: "50%",
                        background:
                          s.status === "ok" ? "var(--success)" :
                          s.status === "offline" ? "var(--danger)" :
                          "var(--text-tertiary)",
                        flexShrink: 0,
                      }}
                      className={s.status === "ok" ? "pulse-dot" : undefined}
                    />
                    <span style={{ fontSize: 12, color: "var(--text-secondary)", fontWeight: 500 }}>
                      {s.label}
                    </span>
                  </div>
                  <span style={{ fontSize: 11, color: "var(--text-tertiary)", fontFamily: "var(--font-mono)" }}>
                    {s.detail}
                  </span>
                </div>
              ))}
            </div>
          </Card>

          {/* Philosophy card */}
          <Card style={{ marginTop: 16, background: "var(--bg-surface)" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8, marginBottom: 12 }}>
              <div style={{ width: 6, height: 6, borderRadius: "50%", background: "var(--accent)" }} className="pulse-dot" />
              <span style={{ fontSize: 12, fontWeight: 500, color: "var(--text-primary)", fontFamily: "var(--font-mono)", textTransform: "uppercase", letterSpacing: "0.05em" }}>
                Intelligence Philosophy
              </span>
            </div>
            <div style={{ fontSize: 13, color: "var(--text-secondary)", lineHeight: 1.6 }}>
              Conclave dynamically allocates exactly the intelligence required. Quality is always prioritized.
              Efficiency is optimized afterwards. Evidence beats confidence.
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
}
