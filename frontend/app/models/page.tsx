"use client";

import { useEffect, useState } from "react";
import { Package, CloudDownload, HardDrive } from "lucide-react";
import type { OllamaModel, MarketplaceModel } from "@/lib/types";
import { modelsApi, isSuccess } from "@/lib/api";
import { ModelCard } from "@/components/models/ModelCard";

export default function ModelsPage() {
  const [activeTab, setActiveTab] = useState<"installed" | "marketplace">("marketplace");
  
  const [installedModels, setInstalledModels] = useState<OllamaModel[]>([]);
  const [marketplaceModels, setMarketplaceModels] = useState<MarketplaceModel[]>([]);
  const [loading, setLoading] = useState(true);

  const fetchData = async () => {
    setLoading(true);
    const [installedRes, marketplaceRes] = await Promise.all([
      modelsApi.getInstalled(),
      modelsApi.getMarketplace(),
    ]);

    if (isSuccess(installedRes)) {
      setInstalledModels(installedRes.data);
    }
    
    if (isSuccess(marketplaceRes)) {
      setMarketplaceModels(marketplaceRes.data);
    }
    setLoading(false);
  };

  useEffect(() => {
    fetchData();
  }, []);

  return (
    <div style={{ padding: "28px 28px 40px", maxWidth: 1200, margin: "0 auto" }}>
      {/* Header */}
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", marginBottom: 32 }}>
        <div>
          <h1 style={{ fontSize: 32, fontWeight: 300, letterSpacing: "-0.04em", margin: "0 0 12px 0", color: "var(--text-primary)" }}>
            Model Library
          </h1>
          <p style={{ fontSize: 16, color: "var(--text-secondary)", margin: 0, maxWidth: 540 }}>
            Manage local AI models. Conclave recommends models based on your hardware's capabilities.
          </p>
        </div>
      </div>

      {/* Tabs */}
      <div style={{ display: "flex", gap: 8, marginBottom: 24, borderBottom: "1px solid var(--border-default)", paddingBottom: 16 }}>
        <button
          onClick={() => setActiveTab("marketplace")}
          style={{
            display: "flex", alignItems: "center", gap: 8,
            background: activeTab === "marketplace" ? "var(--bg-surface)" : "transparent",
            color: activeTab === "marketplace" ? "var(--text-primary)" : "var(--text-secondary)",
            border: activeTab === "marketplace" ? "1px solid var(--border-default)" : "1px solid transparent",
            borderRadius: 8, padding: "8px 16px", fontSize: 14, fontWeight: 500, cursor: "pointer",
            transition: "all 0.2s"
          }}
        >
          <CloudDownload size={16} /> Marketplace
        </button>
        <button
          onClick={() => setActiveTab("installed")}
          style={{
            display: "flex", alignItems: "center", gap: 8,
            background: activeTab === "installed" ? "var(--bg-surface)" : "transparent",
            color: activeTab === "installed" ? "var(--text-primary)" : "var(--text-secondary)",
            border: activeTab === "installed" ? "1px solid var(--border-default)" : "1px solid transparent",
            borderRadius: 8, padding: "8px 16px", fontSize: 14, fontWeight: 500, cursor: "pointer",
            transition: "all 0.2s"
          }}
        >
          <HardDrive size={16} /> Installed 
          <span style={{ 
            background: "var(--bg-base)", border: "1px solid var(--border-default)", padding: "2px 6px", 
            borderRadius: 4, fontSize: 11, marginLeft: 4 
          }}>
            {installedModels.length}
          </span>
        </button>
      </div>

      {/* Content */}
      {loading ? (
        <div style={{ display: "flex", justifyContent: "center", padding: 64, color: "var(--text-tertiary)" }}>
          <div className="pulse-dot" style={{ width: 12, height: 12, borderRadius: "50%", background: "var(--accent)" }} />
        </div>
      ) : (
        <div style={{ 
          display: "grid", 
          gridTemplateColumns: "repeat(auto-fill, minmax(320px, 1fr))", 
          gap: 20 
        }}>
          {activeTab === "marketplace" && marketplaceModels.map(model => (
            <ModelCard 
              key={model.id} 
              model={model} 
              type="marketplace" 
              onInstallComplete={fetchData} 
            />
          ))}
          
          {activeTab === "installed" && installedModels.length === 0 && (
            <div style={{ gridColumn: "1 / -1", textAlign: "center", padding: 64, color: "var(--text-tertiary)", border: "1px dashed var(--border-subtle)", borderRadius: 12 }}>
              No models installed yet. Check the Marketplace to download one.
            </div>
          )}
          
          {activeTab === "installed" && installedModels.map(model => (
            <ModelCard 
              key={model.name} 
              model={model} 
              type="installed" 
              onDelete={fetchData} 
            />
          ))}
        </div>
      )}
    </div>
  );
}
