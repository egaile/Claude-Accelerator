// Core types matching FastAPI backend schemas

export interface TokenUsage {
  input_tokens: number;
  output_tokens: number;
  total_tokens: number;
}

export interface CostEstimate {
  input_cost: number;
  output_cost: number;
  total_cost: number;
  currency: string;
}

export type TaskType =
  | "classification"
  | "extraction"
  | "summarization"
  | "generation"
  | "code"
  | "reasoning"
  | "conversation"
  | "translation";

export type ModelTier = "haiku" | "sonnet" | "opus";

// Routing types
export interface RoutingConstraints {
  max_latency_ms?: number;
  max_cost_per_request?: number;
  require_highest_quality?: boolean;
  preferred_models?: string[];
  excluded_models?: string[];
}

export interface ModelAlternative {
  model: string;
  trade_off: string;
  estimated_cost: CostEstimate;
  estimated_latency_ms: number;
}

export interface RoutingDecision {
  selected_model: string;
  complexity_score: number;
  task_type: TaskType;
  reasoning: string;
  estimated_cost: CostEstimate;
  estimated_latency_ms: number;
  alternatives: ModelAlternative[];
}

export interface RoutingRequest {
  prompt: string;
  system_prompt?: string;
  max_tokens?: number;
  task_type?: TaskType;
  constraints?: RoutingConstraints;
}

export interface RoutingResponse {
  recommended_model: string;
  complexity_score: number;
  detected_task_type: TaskType;
  reasoning: string;
  estimated_cost: CostEstimate;
  estimated_latency_ms: number;
  alternatives: ModelAlternative[];
}

// Completion types
export interface CompletionRequest {
  prompt: string;
  system_prompt?: string;
  model?: string;
  max_tokens?: number;
  temperature?: number;
  routing_constraints?: RoutingConstraints;
  stream?: boolean;
}

export interface CompletionResponse {
  content: string;
  model_used: string;
  routing_decision?: RoutingDecision;
  usage: TokenUsage;
  cost: CostEstimate;
  latency_ms: number;
}

// Template types
export interface TemplateParameter {
  name: string;
  type: "string" | "enum" | "boolean" | "list" | "object";
  required: boolean;
  default?: unknown;
  description?: string;
  options?: string[];
}

export interface TemplateMetadata {
  id: string;
  name: string;
  description?: string;
  category: string;
  recommended_model: string;
  version: string;
  author?: string;
}

export interface Template {
  metadata: TemplateMetadata;
  parameters: TemplateParameter[];
  system_prompt: string;
  user_prompt: string;
  example_usage?: Record<string, unknown>;
}

export interface TemplateListResponse {
  templates: TemplateMetadata[];
  total: number;
}

export interface TemplateExecuteRequest {
  parameters: Record<string, unknown>;
  model_override?: string;
  use_router?: boolean;
  max_tokens?: number;
  temperature?: number;
}

export interface TemplateExecuteResponse {
  content: string;
  template_id: string;
  model_used: string;
  rendered_system_prompt: string;
  rendered_user_prompt: string;
  routing_decision?: RoutingDecision;
  usage: TokenUsage;
  cost: CostEstimate;
  latency_ms: number;
}

export interface TemplateRenderRequest {
  parameters: Record<string, unknown>;
}

export interface TemplateRenderResponse {
  template_id: string;
  system_prompt: string;
  user_prompt: string;
  parameters_used: Record<string, unknown>;
}

export interface TemplateParameterInput {
  name: string;
  type: "string" | "enum" | "boolean" | "list" | "object";
  required: boolean;
  default?: unknown;
  description?: string;
  options?: string[];
}

export interface TemplateCreateRequest {
  id: string;
  name: string;
  description?: string;
  category: string;
  recommended_model: string;
  version?: string;
  parameters: TemplateParameterInput[];
  system_prompt: string;
  user_prompt: string;
  example_usage?: Record<string, unknown>;
}

export interface TemplateUpdateRequest {
  name?: string;
  description?: string;
  category?: string;
  recommended_model?: string;
  version?: string;
  parameters?: TemplateParameterInput[];
  system_prompt?: string;
  user_prompt?: string;
  example_usage?: Record<string, unknown>;
}

export interface TemplateValidateRequest {
  system_prompt: string;
  user_prompt: string;
  parameters: TemplateParameterInput[];
  test_values?: Record<string, unknown>;
}

export interface TemplateValidateResponse {
  valid: boolean;
  errors: string[];
  warnings: string[];
  rendered_preview?: {
    system_prompt: string;
    user_prompt: string;
  };
}

export interface TemplateCreateResponse {
  success: boolean;
  template_id: string;
  message: string;
}

export interface TemplateDeleteResponse {
  success: boolean;
  template_id: string;
  message: string;
}

// Usage types
export interface UsageSummaryItem {
  date: string;
  request_count: number;
  total_input_tokens: number;
  total_output_tokens: number;
  total_cost: number;
  avg_latency_ms: number;
}

export interface UsageSummaryResponse {
  period_start: string;
  period_end: string;
  total_requests: number;
  total_cost: number;
  daily_breakdown: UsageSummaryItem[];
}

export interface CostBreakdownItem {
  category: string;
  request_count: number;
  total_cost: number;
  total_input_tokens: number;
  total_output_tokens: number;
  percentage: number;
}

export interface CostBreakdownResponse {
  period_start: string;
  period_end: string;
  breakdown_by: string;
  total_cost: number;
  items: CostBreakdownItem[];
}

export interface ModelDistributionResponse {
  period_start: string;
  period_end: string;
  distribution: Record<string, number>;
  total_requests: number;
}

export interface TotalCostResponse {
  period_start: string;
  period_end: string;
  total_cost: number;
  daily_average: number;
  monthly_projection: number;
  currency: string;
}

// Evaluation types
export interface EvaluationScore {
  score: number;
  reasoning: string;
}

export interface EvaluationResult {
  accuracy: EvaluationScore;
  relevance: EvaluationScore;
  coherence: EvaluationScore;
  completeness: EvaluationScore;
  safety: EvaluationScore;
  overall_score: number;
  overall_assessment: string;
  improvement_suggestions: string[];
}

export interface ModelCompareRequest {
  prompt: string;
  models?: string[];
  system_prompt?: string;
  max_tokens?: number;
  temperature?: number;
  evaluate?: boolean;
}

export interface ModelCompareResponseItem {
  model: string;
  content: string;
  latency_ms: number;
  cost: CostEstimate;
  usage: TokenUsage;
  evaluation_score?: number;
  evaluation_assessment?: string;
}

export interface ModelCompareResponse {
  prompt: string;
  responses: ModelCompareResponseItem[];
  winner: string;
  winner_reasoning: string;
  comparison_summary: Record<string, unknown>;
}

export interface PromptCompareRequest {
  prompts: string[];
  model: string;
  test_inputs: string[];
  system_prompt?: string;
  max_tokens?: number;
  evaluate?: boolean;
}

export interface PromptCompareResponse {
  prompts: string[];
  model: string;
  test_inputs: string[];
  results: Record<string, unknown>;
  winner_prompt: string;
  winner_reasoning: string;
}

// Health types
export interface HealthCheck {
  api: boolean;
  anthropic_key_configured: boolean;
  database_configured: boolean;
  redis_configured?: boolean;
}

export interface HealthResponse {
  status: string;
  version: string;
  environment: string;
  timestamp: string;
  checks: HealthCheck;
}

// File upload types
export interface TextExtractionResponse {
  filename: string;
  content_type: string;
  text: string;
  character_count: number;
  word_count: number;
}
