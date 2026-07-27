"use client";

import { useEffect, useState } from "react";
import { settingsApi, isSuccess } from "@/lib/api";
import type { SettingsResponse } from "@/lib/types";
import { ProviderCard } from "@/components/settings/ProviderCard";

export default function SettingsPage() {
  const [data, setData] = useState<SettingsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState<"providers" | "general">("providers");

  useEffect(() => {
    fetchSettings();
  }, []);

  const fetchSettings = async () => {
    const res = await settingsApi.get();
    if (isSuccess(res)) {
      setData(res.data);
    }
    setLoading(false);
  };

  const handleSaveKey = async (providerId: string, key: string) => {
    const updateRes = await settingsApi.update({
      api_keys: { [providerId]: key },
    });
    if (isSuccess(updateRes)) {
      setData(updateRes.data);
    }
  };

  const handleTestKey = async (providerId: string, key?: string) => {
    const res = await settingsApi.testProvider(providerId, key);
    if (isSuccess(res)) {
      return { success: res.data.success, message: res.data.message };
    }
    return { success: false, message: "Network error during test." };
  };
  
  const handlePreferenceChange = async (preference: string) => {
    const updateRes = await settingsApi.update({
      provider_preference: preference,
    });
    if (isSuccess(updateRes)) {
      setData(updateRes.data);
    }
  };

  if (loading) {
    return (
      <div style={{ padding: 40, color: "var(--text-tertiary)" }}>
        Loading settings...
      </div>
    );
  }

  if (!data) {
    return (
      <div style={{ padding: 40, color: "var(--danger)" }}>
        Failed to load settings.
      </div>
    );
  }

  return (
    <div style={{ padding: "40px 60px", maxWidth: 1000, margin: "0 auto" }}>
      <header style={{ marginBottom: 40 }}>
        <h1 style={{
          fontSize: 28,
          fontWeight: 700,
          color: "var(--text-primary)",
          letterSpacing: "-0.03em",
          margin: "0 0 8px"
        }}>
          Settings
        </h1>
        <p style={{ fontSize: 14, color: "var(--text-secondary)", margin: 0 }}>
          Manage your AI cloud providers and system preferences.
        </p>
      </header>

      {/* Tabs */}
      <div style={{
        display: "flex",
        gap: 24,
        borderBottom: "1px solid var(--border-subtle)",
        marginBottom: 32,
      }}>
        {[
          { id: "providers", label: "AI Providers" },
          { id: "general", label: "General" },
        ].map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id as any)}
            style={{
              background: "none",
              border: "none",
              padding: "0 0 12px",
              fontSize: 14,
              fontWeight: 500,
              color: activeTab === tab.id ? "var(--text-primary)" : "var(--text-tertiary)",
              borderBottom: activeTab === tab.id ? "2px solid var(--accent)" : "2px solid transparent",
              cursor: "pointer",
              transition: "color 0.2s",
            }}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {activeTab === "providers" && (
        <div className="fade-in-up" style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 24 }}>
          {data.providers.map(p => (
            <ProviderCard
              key={p.provider_id}
              provider={p}
              onSaveKey={handleSaveKey}
              onTest={handleTestKey}
            />
          ))}
        </div>
      )}

      {activeTab === "general" && (
        <div className="fade-in-up" style={{ maxWidth: 600 }}>
          <div style={{
            background: "var(--bg-elevated)",
            border: "1px solid var(--border-subtle)",
            borderRadius: 12,
            padding: 24,
          }}>
            <h3 style={{ fontSize: 16, fontWeight: 600, margin: "0 0 16px" }}>Provider Preference</h3>
            <p style={{ fontSize: 13, color: "var(--text-secondary)", margin: "0 0 20px", lineHeight: 1.5 }}>
              Choose how the AI Council routes its intelligence. Hybrid prefers local models but falls back to cloud providers when complex reasoning is required.
            </p>
            
            <div style={{ display: "flex", gap: 12 }}>
              {["local", "hybrid", "cloud"].map(pref => (
                <button
                  key={pref}
                  onClick={() => handlePreferenceChange(pref)}
                  style={{
                    flex: 1,
                    padding: "12px",
                    borderRadius: 8,
                    border: `1px solid ${data.settings.provider_preference === pref ? "var(--border-accent)" : "var(--border-subtle)"}`,
                    background: data.settings.provider_preference === pref ? "var(--accent-muted)" : "var(--bg-overlay)",
                    color: data.settings.provider_preference === pref ? "var(--text-accent)" : "var(--text-secondary)",
                    fontSize: 14,
                    fontWeight: 500,
                    cursor: "pointer",
                    textTransform: "capitalize",
                  }}
                >
                  {pref}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
