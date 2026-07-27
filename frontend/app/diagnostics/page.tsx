"use client";

import { useState } from "react";
import { intelligenceApi } from "@/lib/api";
import type { DiagnosticReport, DiagnosticCheck } from "@/lib/types";
import { TopBar } from "@/components/layout/TopBar";
import { Activity, AlertCircle, CheckCircle2, ChevronRight, Play, Wrench, XCircle } from "lucide-react";

export default function DiagnosticsPage() {
  const [report, setReport] = useState<DiagnosticReport | null>(null);
  const [loading, setLoading] = useState(false);
  const [repairing, setRepairing] = useState(false);
  const [repairResults, setRepairResults] = useState<string[]>([]);
  const [error, setError] = useState<string | null>(null);

  const runDiagnostics = async () => {
    setLoading(true);
    setRepairResults([]);
    setError(null);
    const res = await intelligenceApi.diagnose();
    if (res.success) {
      setReport(res.data);
    } else {
      setError(res.message);
    }
    setLoading(false);
  };

  const runRepair = async () => {
    setRepairing(true);
    const res = await intelligenceApi.repair();
    if (res.success) {
      setRepairResults(res.data.actions || []);
      // Re-run diagnostics after repair
      await runDiagnostics();
    } else {
      setError(res.message);
    }
    setRepairing(false);
  };

  const getStatusIcon = (status: string) => {
    if (status === "pass") return <CheckCircle2 size={20} className="text-green-500" />;
    if (status === "warning") return <AlertCircle size={20} className="text-orange-500" />;
    if (status === "fail") return <XCircle size={20} className="text-red-500" />;
    return <Activity size={20} className="text-gray-400" />;
  };

  const hasFixableIssues = report?.checks.some(c => c.auto_fixable && c.status !== "pass");

  return (
    <div className="flex-1 flex flex-col h-full bg-base p-8 overflow-y-auto">
      <TopBar title="System Diagnostics" subtitle="One-click health check and auto-repair" />

      <div className="max-w-4xl mx-auto w-full mt-6 space-y-6 stagger">
        {/* Controls */}
        <div className="glass p-6 rounded-2xl border border-default flex justify-between items-center">
          <div>
            <h2 className="text-xl font-semibold mb-1">Diagnostic Tools</h2>
            <p className="text-sm text-secondary">
              Run a deep system inspection to identify missing dependencies, configuration errors, or resource bottlenecks.
            </p>
          </div>
          <div className="flex gap-3">
            <button
              onClick={runDiagnostics}
              disabled={loading || repairing}
              className="flex items-center gap-2 px-6 py-2.5 bg-inverted text-inverted hover:bg-inverted/90 rounded-full font-medium transition-all"
            >
              {loading ? <Activity className="animate-spin" size={16} /> : <Play size={16} />}
              {loading ? "Running..." : "Run Diagnostics"}
            </button>
            {hasFixableIssues && (
              <button
                onClick={runRepair}
                disabled={repairing || loading}
                className="flex items-center gap-2 px-6 py-2.5 bg-orange-500 text-white hover:bg-orange-600 rounded-full font-medium transition-all shadow-[0_0_15px_rgba(249,115,22,0.3)]"
              >
                {repairing ? <Activity className="animate-spin" size={16} /> : <Wrench size={16} />}
                {repairing ? "Repairing..." : "Auto-Repair"}
              </button>
            )}
          </div>
        </div>

        {error && (
          <div className="p-4 bg-red-500/10 border border-red-500/20 rounded-xl text-red-600 text-sm">
            {error}
          </div>
        )}

        {repairResults.length > 0 && (
          <div className="p-5 bg-green-500/10 border border-green-500/20 rounded-xl">
            <h3 className="text-sm font-semibold text-green-700 mb-2 flex items-center gap-2">
              <CheckCircle2 size={16} /> Repair Actions Completed
            </h3>
            <ul className="space-y-1 text-sm text-green-600/90 list-disc pl-6">
              {repairResults.map((res, i) => (
                <li key={i}>{res}</li>
              ))}
            </ul>
          </div>
        )}

        {/* Results */}
        {report && (
          <div className="glass rounded-2xl border border-default overflow-hidden">
            <div className="px-6 py-4 border-b border-default bg-surface/50 flex justify-between items-center">
              <div className="font-medium flex items-center gap-2">
                Diagnostic Results
                <span className={`px-2 py-0.5 rounded-full text-xs font-semibold uppercase tracking-wider ${
                  report.overall === "pass" ? "bg-green-100 text-green-700" :
                  report.overall === "warning" ? "bg-orange-100 text-orange-700" :
                  "bg-red-100 text-red-700"
                }`}>
                  {report.overall}
                </span>
              </div>
              <div className="text-xs text-tertiary font-mono">
                Completed in {report.duration_ms}ms
              </div>
            </div>

            <div className="divide-y divide-default">
              {report.checks.map((check, i) => (
                <div key={i} className="p-6 flex gap-4 hover:bg-surface/30 transition-colors">
                  <div className="mt-0.5">{getStatusIcon(check.status)}</div>
                  <div className="flex-1">
                    <div className="flex justify-between items-start mb-1">
                      <div className="font-medium">{check.name}</div>
                      {check.auto_fixable && check.status !== "pass" && (
                        <div className="text-xs bg-orange-100 text-orange-700 px-2 py-0.5 rounded-full flex items-center gap-1 font-medium">
                          <Wrench size={10} /> Auto-fixable
                        </div>
                      )}
                    </div>
                    <div className="text-sm text-secondary mb-2">{check.message}</div>
                    {check.status !== "pass" && check.fix_description && (
                      <div className="text-sm bg-surface p-3 rounded-lg border border-subtle text-primary flex items-start gap-2">
                        <ChevronRight size={16} className="mt-0.5 text-tertiary" />
                        <span>{check.fix_description}</span>
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {!report && !loading && (
          <div className="text-center py-20 text-tertiary">
            <Activity size={48} className="mx-auto mb-4 opacity-20" />
            <p>Run diagnostics to inspect your system environment.</p>
          </div>
        )}
      </div>
    </div>
  );
}
