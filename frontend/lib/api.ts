// Conclave Frontend — API Client
// Thin typed wrapper around fetch for the FastAPI backend.
// Updated for v1.1: The Intelligence Update

import type {
  ApiResponse,
  ApiSuccess,
  HardwareScanResponse,
  HealthStatus,
} from "./types";

export const API_BASE = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";
const API_V1 = `${API_BASE}/api/v1`;

// ── Core Fetcher ──────────────────────────────────────────────────────────────

async function request<T>(
  path: string,
  options?: RequestInit
): Promise<ApiResponse<T>> {
  try {
    const res = await fetch(`${API_V1}${path}`, {
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
      },
      ...options,
    });

    const data = await res.json();

    if (!res.ok) {
      return {
        success: false,
        error: data.error ?? "REQUEST_FAILED",
        message: data.message ?? `HTTP ${res.status}`,
      };
    }

    return data as ApiSuccess<T>;
  } catch (err) {
    return {
      success: false,
      error: "NETWORK_ERROR",
      message: err instanceof Error ? err.message : "Network request failed",
    };
  }
}

// ── Health ────────────────────────────────────────────────────────────────────

export const healthApi = {
  check: () => request<HealthStatus>("/health"),
  ready: () => request<HealthStatus>("/health/ready"),
};

// ── Hardware ──────────────────────────────────────────────────────────────────

export const hardwareApi = {
  /** Get the latest scan. Auto-triggers a scan if none exists. */
  getLatest: () => request<HardwareScanResponse>("/hardware/latest"),

  /** Run a fresh hardware scan. */
  runScan: () =>
    request<HardwareScanResponse>("/hardware/scan", { method: "POST" }),

  /** Get a specific scan by ID. */
  getById: (id: string) => request<HardwareScanResponse>(`/hardware/${id}`),
};

// ── Council ───────────────────────────────────────────────────────────────────
import type { DeliberationResponse } from "./types";

export const councilApi = {
  /** Submit a task to the AI Council. */
  deliberate: (query: string, preferred_model?: string) =>
    request<DeliberationResponse>("/council/deliberate", {
      method: "POST",
      body: JSON.stringify({ query, preferred_model }),
    }),
};

// ── Models ────────────────────────────────────────────────────────────────────
import type { OllamaModel, MarketplaceModel } from "./types";

export const modelsApi = {
  /** List installed models */
  getInstalled: () => request<OllamaModel[]>("/models/installed"),

  /** Get marketplace recommendations */
  getMarketplace: () => request<MarketplaceModel[]>("/models/marketplace"),

  /** Delete a model */
  deleteModel: (name: string) =>
    request<boolean>(`/models/${encodeURIComponent(name)}`, { method: "DELETE" }),
    
  // Note: Pulling uses SSE and is handled directly in the component via EventSource
};

// ── Chat ──────────────────────────────────────────────────────────────────────

const API_BASE_RAW = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export const chatApi = {
  /**
   * Stream a chat response via SSE.
   * Returns an abort controller so the caller can cancel the stream.
   */
  streamChat: (
    message: string,
    onEvent: (event: { type: string; data: Record<string, unknown> }) => void,
    onDone: () => void,
    onError: (err: string) => void,
    preferredModel?: string,
    conversationId?: string,
  ): AbortController => {
    const controller = new AbortController();

    fetch(`${API_BASE_RAW}/api/v1/chat/stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        message,
        preferred_model: preferredModel || undefined,
        conversation_id: conversationId || undefined,
      }),
      signal: controller.signal,
    })
      .then(async (response) => {
        if (!response.body) {
          onError("No response body");
          return;
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";

        while (true) {
          const { value, done } = await reader.read();
          if (done) break;

          buffer += decoder.decode(value, { stream: true });
          const lines = buffer.split("\n");
          buffer = lines.pop() || "";

          let currentEvent = "";
          for (const line of lines) {
            if (line.startsWith("event: ")) {
              currentEvent = line.substring(7).trim();
            } else if (line.startsWith("data: ") && currentEvent) {
              try {
                const data = JSON.parse(line.substring(6));
                if (currentEvent === "done") {
                  onDone();
                } else {
                  onEvent({ type: currentEvent, data });
                }
              } catch {
                // skip malformed JSON
              }
              currentEvent = "";
            }
          }
        }

        onDone();
      })
      .catch((err) => {
        if (err.name !== "AbortError") {
          onError(err instanceof Error ? err.message : "Stream failed");
        }
      });

    return controller;
  },
};

// ── Settings ──────────────────────────────────────────────────────────────────
import type {
  SettingsResponse,
  SettingsUpdateRequest,
  TestProviderResponse,
} from "./types";

export const settingsApi = {
  get: () => request<SettingsResponse>("/settings"),
  
  update: (data: SettingsUpdateRequest) =>
    request<SettingsResponse>("/settings", {
      method: "PUT",
      body: JSON.stringify(data),
    }),
    
  testProvider: (provider_id: string, api_key?: string) =>
    request<TestProviderResponse>("/settings/test-provider", {
      method: "POST",
      body: JSON.stringify({ provider_id, api_key }),
    }),
};

// ── v1.1: Profiles ───────────────────────────────────────────────────────────
import type { CouncilProfile, WorkspaceProfile } from "./types";

export const profilesApi = {
  /** List all council profiles */
  listCouncil: () => request<CouncilProfile[]>("/profiles/council"),
  
  /** Get active council profile */
  getActive: () => request<{ active_profile_id: string; profile: CouncilProfile }>("/profiles/council/active"),
  
  /** Set active council profile */
  setActive: (profileId: string) =>
    request<{ active_profile_id: string; profile: CouncilProfile }>(
      `/profiles/council/active/${profileId}`,
      { method: "PUT" },
    ),
  
  /** Get a specific council profile */
  getCouncil: (id: string) => request<CouncilProfile>(`/profiles/council/${id}`),
  
  /** Create a council profile */
  createCouncil: (data: { name: string; description?: string; role_assignments?: Array<{ role: string; model?: string }> }) =>
    request<CouncilProfile>("/profiles/council", {
      method: "POST",
      body: JSON.stringify(data),
    }),
  
  /** Delete a council profile */
  deleteCouncil: (id: string) =>
    request<boolean>(`/profiles/council/${id}`, { method: "DELETE" }),
  
  /** List workspace profiles */
  listWorkspace: () => request<WorkspaceProfile[]>("/profiles/workspace"),
  
  /** Get a workspace profile */
  getWorkspace: (id: string) => request<WorkspaceProfile>(`/profiles/workspace/${id}`),
};

// ── v1.1: Environment ────────────────────────────────────────────────────────
import type { EnvironmentStatus } from "./types";

export const environmentApi = {
  /** Full environment health check */
  getStatus: () => request<EnvironmentStatus>("/environment/status"),
  
  /** Attempt to start Ollama */
  startOllama: () =>
    request<{ started: boolean }>("/environment/start-ollama", { method: "POST" }),
  
  /** Get model recommendations based on hardware */
  getRecommendations: () =>
    request<Array<{ name: string; recommended: boolean; reason: string }>>("/environment/recommendations"),
};

// ── v1.1: Intelligence & Diagnostics ─────────────────────────────────────────
import type { IntelligenceHealthReport, DiagnosticReport } from "./types";

export const intelligenceApi = {
  /** Get system health dashboard */
  getHealth: () => request<IntelligenceHealthReport>("/intelligence/health"),
  
  /** Run diagnostic checks */
  diagnose: () =>
    request<DiagnosticReport>("/intelligence/diagnose", { method: "POST" }),
  
  /** Auto-repair detected issues */
  repair: () =>
    request<{ actions: string[] }>("/intelligence/repair", { method: "POST" }),
};

// ── Utility ───────────────────────────────────────────────────────────────────

/** Type guard to check if an API response is successful. */
export function isSuccess<T>(
  response: ApiResponse<T>
): response is ApiSuccess<T> {
  return response.success === true;
}
