"use client";

import { useEffect, useState } from "react";
import { intelligenceApi } from "@/lib/api";
import type { IntelligenceHealthReport, ServiceHealth } from "@/lib/types";
import { Activity, AlertTriangle, CheckCircle, Cpu, Database, HardDrive, Server, Zap, RefreshCw, XCircle } from "lucide-react";
import { TopBar } from "@/components/layout/TopBar";

export default function IntelligencePage() {
  const [report, setReport] = useState<IntelligenceHealthReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [refreshing, setRefreshing] = useState(false);

  const fetchHealth = async () => {
    setRefreshing(true);
    const res = await intelligenceApi.getHealth();
    if (res.success) {
      setReport(res.data);
      setError(null);
    } else {
      setError(res.message);
    }
    setLoading(false);
    setRefreshing(false);
  };

  useEffect(() => {
    fetchHealth();
    const interval = setInterval(fetchHealth, 15000);
    return () => clearInterval(interval);
  }, []);

  const getStatusColor = (status: string) => {
    switch (status) {
      case "ok": return "var(--success)";
      case "degraded": return "var(--warning)";
      case "critical":
      case "unavailable": return "var(--danger)";
      default: return "var(--text-tertiary)";
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case "ok": return <CheckCircle size={18} color="var(--success)" />;
      case "degraded": return <AlertTriangle size={18} color="var(--warning)" />;
      case "critical":
      case "unavailable": return <XCircle size={18} color="var(--danger)" />;
      default: return <Activity size={18} color="var(--text-tertiary)" />;
    }
  };

  if (loading) {
    return (
      <div className="flex-1 flex flex-col h-full bg-base p-8">
        <TopBar title="Intelligence Health" subtitle="Real-time system monitoring" />
        <div className="flex-1 flex items-center justify-center">
          <Activity className="pulse-dot" size={32} color="var(--accent)" />
        </div>
      </div>
    );
  }

  return (
    <div className="flex-1 flex flex-col h-full bg-base p-8 overflow-y-auto">
      <TopBar title="Intelligence Health" subtitle="Real-time system monitoring" />
      
      <div className="max-w-5xl mx-auto w-full mt-6 space-y-6 stagger">
        <div className="flex justify-between items-center glass p-6 rounded-2xl border border-default">
          <div>
            <h2 className="text-xl font-semibold mb-1">System Status</h2>
            <div className="flex items-center gap-2 text-sm text-secondary">
              <span className="relative flex h-3 w-3">
                {report?.overall_status === "ok" && <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>}
                <span className={`relative inline-flex rounded-full h-3 w-3 ${report?.overall_status === "ok" ? "bg-green-500" : report?.overall_status === "degraded" ? "bg-orange-500" : "bg-red-500"}`}></span>
              </span>
              <span className="capitalize">{report?.overall_status || "Unknown"}</span>
              <span className="mx-2">•</span>
              <span>Uptime: {report ? Math.floor(report.uptime_seconds / 60) : 0}m {report ? Math.floor(report.uptime_seconds % 60) : 0}s</span>
            </div>
          </div>
          <button 
            onClick={fetchHealth} 
            disabled={refreshing}
            className="flex items-center gap-2 px-4 py-2 bg-surface hover:bg-hover rounded-full border border-subtle transition-colors text-sm font-medium"
          >
            <RefreshCw size={14} className={refreshing ? "animate-spin" : ""} />
            Refresh
          </button>
        </div>

        {error && (
          <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-600 text-sm flex items-center gap-3">
            <AlertTriangle size={16} />
            {error}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {report?.services.map((svc, i) => (
            <div key={i} className="glass p-5 rounded-xl border border-default card-hover">
              <div className="flex justify-between items-start mb-4">
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-surface border border-subtle">
                    {svc.name === "Backend API" ? <Server size={18} /> : 
                     svc.name === "Database" ? <Database size={18} /> :
                     svc.name === "Ollama" ? <Zap size={18} /> :
                     svc.name === "Models" ? <Activity size={18} /> :
                     svc.name === "GPU" ? <Cpu size={18} /> :
                     <HardDrive size={18} />}
                  </div>
                  <div className="font-medium">{svc.name}</div>
                </div>
                {getStatusIcon(svc.status)}
              </div>
              
              <div className="text-sm text-secondary mb-3 min-h-[40px]">
                {svc.detail || "No details available"}
              </div>
              
              <div className="flex items-center justify-between mt-auto">
                <div className="text-xs uppercase tracking-wider font-medium" style={{ color: getStatusColor(svc.status) }}>
                  {svc.status}
                </div>
                {svc.latency_ms !== null && (
                  <div className="text-xs text-tertiary font-mono">
                    {svc.latency_ms.toFixed(1)}ms
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>

        {report?.errors && report.errors.length > 0 && (
          <div className="mt-8">
            <h3 className="text-lg font-medium mb-4 flex items-center gap-2">
              <AlertTriangle size={18} color="var(--warning)" />
              System Warnings & Errors
            </h3>
            <div className="space-y-2">
              {report.errors.map((err, i) => (
                <div key={i} className="p-4 glass rounded-lg border border-default text-sm text-secondary">
                  {err}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
