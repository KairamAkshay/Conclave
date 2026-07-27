"use client";

import { useState, useEffect } from "react";
import { Download, Trash2, Cpu, Database, Play } from "lucide-react";
import type { MarketplaceModel, OllamaModel, PullProgress } from "@/lib/types";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { modelsApi } from "@/lib/api";

interface Props {
  model: MarketplaceModel | OllamaModel;
  type: "installed" | "marketplace";
  onDelete?: () => void;
  onInstallComplete?: () => void;
}

export function ModelCard({ model, type, onDelete, onInstallComplete }: Props) {
  const [isPulling, setIsPulling] = useState(false);
  const [isDeleting, setIsDeleting] = useState(false);
  const [progress, setProgress] = useState<PullProgress | null>(null);

  // Cast based on type
  const mModel = type === "marketplace" ? (model as MarketplaceModel) : null;
  const oModel = type === "installed" ? (model as OllamaModel) : null;

  const id = mModel?.id || oModel?.name || "";
  const name = mModel?.name || oModel?.name || "";
  const sizeGb = oModel ? (oModel.size / (1024 ** 3)).toFixed(1) : mModel?.memory_req_gb.toFixed(1);

  const handleInstall = () => {
    setIsPulling(true);
    setProgress(null);
    
    // Use standard EventSource pointing to our FastAPI endpoint
    const baseUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
    const url = `${baseUrl}/api/v1/models/pull`;
    
    // EventSource doesn't support POST natively with body in standard browser APIs without external libs.
    // So we use standard fetch to trigger the stream, and read the body stream manually.
    
    fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: id }),
    })
      .then(async (response) => {
        if (!response.body) return;
        
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        
        let done = false;
        while (!done) {
          const { value, done: doneReading } = await reader.read();
          done = doneReading;
          if (value) {
            const chunk = decoder.decode(value);
            // Chunk might contain multiple SSE messages
            const lines = chunk.split("\n");
            for (const line of lines) {
              if (line.startsWith("data: ")) {
                try {
                  const data = JSON.parse(line.substring(6)) as PullProgress;
                  setProgress(data);
                  if (data.status === "success" || data.status?.includes("success")) {
                    done = true;
                    if (onInstallComplete) onInstallComplete();
                  }
                  if (data.error) {
                    done = true;
                  }
                } catch (e) {
                  // Ignore malformed json
                }
              }
            }
          }
        }
      })
      .catch((err) => {
        console.error("Install failed", err);
        setProgress({ status: "error", error: "Connection failed" });
      })
      .finally(() => {
        setIsPulling(false);
      });
  };

  const handleDelete = async () => {
    if (!confirm(`Are you sure you want to delete ${name}?`)) return;
    setIsDeleting(true);
    await modelsApi.deleteModel(id);
    setIsDeleting(false);
    if (onDelete) onDelete();
  };

  const pct = progress?.total && progress?.completed
    ? Math.round((progress.completed / progress.total) * 100)
    : 0;

  return (
    <Card padding={20} style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
        <div>
          <h3 style={{ fontSize: 16, fontWeight: 600, color: "var(--text-primary)", margin: "0 0 4px" }}>
            {name}
          </h3>
          <div style={{ fontSize: 13, color: "var(--text-tertiary)" }}>
            {mModel?.developer || "Local"} • {sizeGb} GB
          </div>
        </div>
        
        {mModel?.recommended && (
          <Badge label="Recommended" variant="success" />
        )}
      </div>

      {/* Description */}
      {mModel?.description && (
        <div style={{ fontSize: 13, color: "var(--text-secondary)", lineHeight: 1.5 }}>
          {mModel.description}
        </div>
      )}

      {/* Capabilities */}
      {mModel?.capabilities && (
        <div style={{ display: "flex", flexWrap: "wrap", gap: 6 }}>
          {mModel.capabilities.map((cap) => (
            <Badge key={cap} label={cap} variant="default" size="sm" />
          ))}
        </div>
      )}

      {/* Actions / Progress */}
      <div style={{ marginTop: "auto", paddingTop: 16, borderTop: "1px solid var(--border-subtle)" }}>
        
        {isPulling ? (
          <div style={{ display: "flex", flexDirection: "column", gap: 8 }}>
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 12, color: "var(--text-secondary)" }}>
              <span>{progress?.status || "Starting download..."}</span>
              <span>{pct}%</span>
            </div>
            <div style={{ height: 4, background: "var(--bg-overlay)", borderRadius: 2, overflow: "hidden" }}>
              <div 
                style={{ 
                  height: "100%", 
                  background: "var(--accent)", 
                  width: `${pct}%`,
                  transition: "width 0.2s ease-out" 
                }} 
              />
            </div>
          </div>
        ) : (
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            
            {type === "marketplace" ? (
              <div style={{ fontSize: 12, color: mModel?.recommended ? "var(--success)" : "var(--warning)" }}>
                {mModel?.reason}
              </div>
            ) : (
              <div style={{ fontSize: 12, color: "var(--text-tertiary)" }}>
                Updated {new Date(oModel?.modified_at || "").toLocaleDateString()}
              </div>
            )}

            {type === "marketplace" ? (
              <button
                onClick={handleInstall}
                style={{
                  display: "flex", alignItems: "center", gap: 6,
                  background: "var(--accent)", color: "white",
                  border: "none", borderRadius: 6, padding: "6px 12px",
                  fontSize: 13, fontWeight: 500, cursor: "pointer"
                }}
              >
                <Download size={14} /> Install
              </button>
            ) : (
              <button
                onClick={handleDelete}
                disabled={isDeleting}
                style={{
                  display: "flex", alignItems: "center", gap: 6,
                  background: "transparent", color: "var(--danger)",
                  border: "1px solid var(--danger-muted)", borderRadius: 6, padding: "6px 12px",
                  fontSize: 13, fontWeight: 500, cursor: isDeleting ? "not-allowed" : "pointer",
                  opacity: isDeleting ? 0.5 : 1
                }}
              >
                <Trash2 size={14} /> Delete
              </button>
            )}
            
          </div>
        )}
      </div>
    </Card>
  );
}
