// Conclave Frontend — TypeScript Types
// Mirrors the Pydantic schemas from the backend
// Updated for v1.1: The Intelligence Update

export interface CPUInfo {
  name: string | null;
  cores_physical: number | null;
  cores_logical: number | null;
  frequency_mhz: number | null;
  usage_percent: number | null;
}

export interface GPUInfo {
  available: boolean;
  name: string | null;
  vram_total_gb: number | null;
  vram_free_gb: number | null;
  cuda_available: boolean;
  cuda_version: string | null;
  cuda_device_count: number;
}

export interface MemoryInfo {
  total_gb: number | null;
  available_gb: number | null;
  usage_percent: number | null;
}

export interface DiskInfo {
  total_gb: number | null;
  free_gb: number | null;
}

export interface OllamaInfo {
  installed: boolean;
  version: string | null;
  running: boolean;
  models_count: number;
}

export interface AICapabilityInfo {
  score: number;
  tier: "minimal" | "basic" | "capable" | "powerful" | "extreme";
  tier_label: string;
  description: string;
  recommended_model_size: string;
  recommended_models: string[];
  max_model_size_gb: number;
  can_run_vision: boolean;
  can_run_function_calling: boolean;
  can_run_coding: boolean;
  score_breakdown: Record<string, number>;
  upgrade_suggestions: string[];
}

export interface HardwareScanResponse {
  id: string;
  created_at: string;
  os_name: string;
  os_version: string;
  os_architecture: string | null;
  hostname: string | null;
  python_version: string | null;
  cpu: CPUInfo;
  gpu: GPUInfo;
  memory: MemoryInfo;
  disk: DiskInfo;
  ollama: OllamaInfo;
  ai_capability: AICapabilityInfo;
}

export interface HealthStatus {
  status: "ok" | "degraded" | "down";
  version: string;
  environment: string;
  services: Record<string, string>;
  uptime_seconds: number | null;
}

export interface ApiSuccess<T> {
  success: true;
  data: T;
  message: string | null;
}

export interface ApiError {
  success: false;
  error: string;
  message: string;
  request_id?: string;
}

export type ApiResponse<T> = ApiSuccess<T> | ApiError;

// ── Council ───────────────────────────────────────────────────────────────────

export interface TimelineEvent {
  stage: string;
  summary: string;
  duration_ms: number;
  timestamp: string;
}

export interface TaskPlan {
  task_type: string;
  complexity: string;
  selected_experts: string[];
  reasoning: string;
  subtasks: string[];
  model_used: string | null;
  duration_ms: number;
  fallback_used: boolean;
}

export interface ExpertTurn {
  role: string;
  display_name: string;
  model_used: string;
  content: string;
  tokens_generated: number | null;
  tokens_input: number | null;
  duration_ms: number;
  error: string | null;
}

export interface DevilsAdvocateTurn {
  model_used: string;
  content: string;
  verdict: string;
  duration_ms: number;
  error: string | null;
}

export interface JudgeTurn {
  model_used: string;
  synthesis: string;
  confidence: number;
  reasoning: string;
  consensus: boolean;
  addressed_critiques: string;
  duration_ms: number;
  error: string | null;
}

// ── v1.1: Decision Engine ────────────────────────────────────────────────────

export interface DecisionResult {
  intelligence_level: "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
  task_type: string;
  domain: string;
  complexity: string;
  risk: string;
  required_experts: string[];
  skip_council: boolean;
  reasoning: string;
  duration_ms: number;
}

// ── v1.1: Token Economy ──────────────────────────────────────────────────────

export interface TokenEconomyResult {
  pipeline_mode: "single" | "partial" | "full" | "critical";
  model_recommendation: string | null;
  prefer_local: boolean;
  estimated_token_budget: number;
  optimization_reasoning: string;
  tokens_saved_estimate: number;
  duration_ms: number;
}

// ── v1.1: Architect ──────────────────────────────────────────────────────────

export interface ArchitectDecision {
  proceed: boolean;
  simplification: string;
  reasoning: string;
  architecture_notes: string;
  model_used: string;
  duration_ms: number;
  error: string | null;
}

// ── v1.1: Guardian ───────────────────────────────────────────────────────────

export interface GuardianReport {
  approved: boolean;
  issues: string[];
  revision_notes: string;
  quality_score: number;
  iteration: number;
  model_used: string;
  duration_ms: number;
  error: string | null;
}

// ── v1.1: Explainability ─────────────────────────────────────────────────────

export interface ExplainabilityData {
  why_this_model: string;
  why_this_route: string;
  why_these_experts: string;
  why_this_confidence: string;
  decision_reasoning: string;
  token_economy_reasoning: string;
  architect_reasoning: string;
  guardian_reasoning: string;
}

// ── Updated Deliberation Response ────────────────────────────────────────────

export interface DeliberationResponse {
  session_id: string;
  query: string;
  started_at: string;
  pipeline_mode: string;
  ollama_available: boolean;
  model_selected: string | null;
  total_duration_ms: number;
  stage_errors: string[];
  plan: TaskPlan | null;
  expert_turns: ExpertTurn[];
  devils_advocate: DevilsAdvocateTurn | null;
  judge: JudgeTurn | null;
  decision: DecisionResult | null;
  token_economy: TokenEconomyResult | null;
  architect: ArchitectDecision | null;
  guardian: GuardianReport | null;
  response: string | null;
  synthesizer_output: string | null;
  explainability: ExplainabilityData | null;
  timeline: TimelineEvent[];
}

// ── Models ────────────────────────────────────────────────────────────────────

export interface OllamaModel {
  name: string;
  size: number;
  digest: string | null;
  modified_at: string | null;
}

export interface MarketplaceModel {
  id: string;
  name: string;
  description: string;
  developer: string;
  parameters: string;
  capabilities: string[];
  memory_req_gb: number;
  recommended: boolean;
  reason: string | null;
}

export interface PullProgress {
  status: string;
  digest?: string;
  total?: number;
  completed?: number;
  error?: string;
}

// ── Workspace / Chat ─────────────────────────────────────────────────────────

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  timestamp: string;
  model_used?: string;
  confidence?: number;
  experts_used?: string[];
  duration_ms?: number;
}

export interface Conversation {
  id: string;
  title: string;
  messages: ChatMessage[];
  created_at: string;
  updated_at: string;
}

export interface ChatStreamEvent {
  type: "status" | "answer" | "error" | "done";
}

// ── Settings ─────────────────────────────────────────────────────────────────

export interface ProviderConfig {
  provider_id: string;
  api_key?: string;
  is_configured: boolean;
}

export interface UserSettings {
  provider_preference: string;
}

export interface SettingsResponse {
  providers: ProviderConfig[];
  settings: UserSettings;
}

export interface SettingsUpdateRequest {
  provider_preference?: string;
  api_keys?: Record<string, string>;
}

export interface TestProviderResponse {
  success: boolean;
  message: string;
}

// ── v1.1: Profiles ───────────────────────────────────────────────────────────

export interface CouncilRoleAssignment {
  role: string;
  model: string | null;
}

export interface CouncilProfile {
  id: string;
  name: string;
  description: string;
  role_assignments: CouncilRoleAssignment[];
  is_default: boolean;
  workspace_type: string | null;
}

export interface WorkspaceProfile {
  id: string;
  name: string;
  type: string;
  description: string;
  council_profile_id: string;
  recommended_models: string[];
  settings: Record<string, unknown>;
}

// ── v1.1: Intelligence Health ────────────────────────────────────────────────

export interface ServiceHealth {
  name: string;
  status: "ok" | "degraded" | "unavailable" | "unknown";
  latency_ms: number | null;
  detail: string;
}

export interface IntelligenceHealthReport {
  overall_status: "ok" | "degraded" | "critical";
  timestamp: string;
  services: ServiceHealth[];
  gpu_status: Record<string, unknown> | null;
  memory_status: Record<string, unknown> | null;
  errors: string[];
  uptime_seconds: number;
}

// ── v1.1: Diagnostics ────────────────────────────────────────────────────────

export interface DiagnosticCheck {
  name: string;
  status: "pass" | "warning" | "fail";
  message: string;
  auto_fixable: boolean;
  fix_description: string;
}

export interface DiagnosticReport {
  overall: "pass" | "warning" | "fail";
  checks: DiagnosticCheck[];
  duration_ms: number;
  recommendations: string[];
}

// ── v1.1: Environment ────────────────────────────────────────────────────────

export interface EnvironmentStatus {
  ollama_installed: boolean;
  ollama_running: boolean;
  ollama_version: string | null;
  backend_running: boolean;
  database_available: boolean;
  models_installed: number;
  models_list: string[];
  hardware_detected: boolean;
  gpu_available: boolean;
  errors: string[];
  recommendations: string[];
  all_healthy: boolean;
}
