"use client";

import { useState } from "react";
import { Header } from "@/components/layout/header";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { SimpleCode } from "@/components/shared/code-snippet";
import {
  ChevronDown,
  ChevronRight,
  Copy,
  Check,
  Zap,
  FileCode2,
  BarChart3,
  Heart,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface Endpoint {
  id: string;
  method: "GET" | "POST" | "PUT" | "DELETE";
  path: string;
  title: string;
  description: string;
  category: string;
  requestBody?: {
    contentType: string;
    schema: Record<string, unknown>;
    example: Record<string, unknown>;
  };
  responseBody?: {
    contentType: string;
    schema: Record<string, unknown>;
    example: Record<string, unknown>;
  };
  parameters?: {
    name: string;
    in: "path" | "query" | "header";
    type: string;
    required: boolean;
    description: string;
  }[];
  curlExample: string;
}

const endpoints: Endpoint[] = [
  {
    id: "health",
    method: "GET",
    path: "/v1/health",
    title: "Health Check",
    description: "Check if the API is running and healthy",
    category: "System",
    responseBody: {
      contentType: "application/json",
      schema: {
        status: "string",
        version: "string",
        timestamp: "string (ISO 8601)",
      },
      example: {
        status: "healthy",
        version: "1.0.0",
        timestamp: "2024-01-15T10:30:00Z",
      },
    },
    curlExample: `curl -X GET "http://localhost:8080/v1/health"`,
  },
  {
    id: "route",
    method: "POST",
    path: "/v1/route",
    title: "Get Routing Recommendation",
    description:
      "Analyze a prompt and get a model recommendation based on task complexity",
    category: "Routing",
    requestBody: {
      contentType: "application/json",
      schema: {
        prompt: "string (required)",
        task_type: "string (optional)",
        max_tokens: "integer (optional)",
      },
      example: {
        prompt: "Summarize this document in 3 bullet points...",
        task_type: "summarization",
        max_tokens: 500,
      },
    },
    responseBody: {
      contentType: "application/json",
      schema: {
        recommended_model: "string",
        complexity_score: "float (0.0-1.0)",
        reasoning: "string",
        estimated_cost: "object",
      },
      example: {
        recommended_model: "claude-3-haiku-20240307",
        complexity_score: 0.25,
        reasoning:
          "Simple summarization task with low complexity indicators",
        estimated_cost: {
          input_cost: 0.0001,
          estimated_output_cost: 0.0005,
          total_estimated: 0.0006,
        },
      },
    },
    curlExample: `curl -X POST "http://localhost:8080/v1/route" \\
  -H "Content-Type: application/json" \\
  -d '{
    "prompt": "Summarize this document...",
    "task_type": "summarization"
  }'`,
  },
  {
    id: "complete",
    method: "POST",
    path: "/v1/complete",
    title: "Execute Completion",
    description:
      "Execute a completion with automatic model routing based on task complexity",
    category: "Routing",
    requestBody: {
      contentType: "application/json",
      schema: {
        prompt: "string (required)",
        system: "string (optional)",
        task_type: "string (optional)",
        model: "string (optional - overrides routing)",
        max_tokens: "integer (optional, default: 1024)",
        temperature: "float (optional, default: 0.7)",
        use_router: "boolean (optional, default: true)",
      },
      example: {
        prompt: "What are the key benefits of cloud computing?",
        system: "You are a helpful technology consultant.",
        task_type: "generation",
        max_tokens: 500,
        use_router: true,
      },
    },
    responseBody: {
      contentType: "application/json",
      schema: {
        content: "string",
        model_used: "string",
        routing_decision: "object",
        usage: "object",
        cost: "object",
      },
      example: {
        content: "Cloud computing offers several key benefits...",
        model_used: "claude-3-haiku-20240307",
        routing_decision: {
          complexity_score: 0.3,
          recommended_model: "claude-3-haiku-20240307",
        },
        usage: {
          input_tokens: 45,
          output_tokens: 320,
          total_tokens: 365,
        },
        cost: {
          input_cost: 0.000011,
          output_cost: 0.0004,
          total_cost: 0.000411,
        },
      },
    },
    curlExample: `curl -X POST "http://localhost:8080/v1/complete" \\
  -H "Content-Type: application/json" \\
  -d '{
    "prompt": "What are the key benefits of cloud computing?",
    "system": "You are a helpful technology consultant.",
    "max_tokens": 500,
    "use_router": true
  }'`,
  },
  {
    id: "templates-list",
    method: "GET",
    path: "/v1/templates",
    title: "List Templates",
    description: "Get a list of all available prompt templates",
    category: "Templates",
    parameters: [
      {
        name: "category",
        in: "query",
        type: "string",
        required: false,
        description: "Filter by category (e.g., extraction, classification)",
      },
    ],
    responseBody: {
      contentType: "application/json",
      schema: {
        templates: "array of Template objects",
      },
      example: {
        templates: [
          {
            id: "extraction_v1",
            name: "Data Extraction",
            description: "Extract structured data from text",
            category: "extraction",
            recommended_model: "sonnet",
          },
          {
            id: "classification_v1",
            name: "Text Classification",
            description: "Classify text into categories",
            category: "classification",
            recommended_model: "haiku",
          },
        ],
      },
    },
    curlExample: `curl -X GET "http://localhost:8080/v1/templates"

# With category filter
curl -X GET "http://localhost:8080/v1/templates?category=extraction"`,
  },
  {
    id: "templates-get",
    method: "GET",
    path: "/v1/templates/{template_id}",
    title: "Get Template Details",
    description: "Get detailed information about a specific template",
    category: "Templates",
    parameters: [
      {
        name: "template_id",
        in: "path",
        type: "string",
        required: true,
        description: "The template identifier (e.g., extraction_v1)",
      },
    ],
    responseBody: {
      contentType: "application/json",
      schema: {
        id: "string",
        name: "string",
        description: "string",
        category: "string",
        version: "string",
        recommended_model: "string",
        parameters: "array of Parameter objects",
        system_prompt: "string",
        user_prompt_template: "string",
      },
      example: {
        id: "extraction_v1",
        name: "Data Extraction",
        description: "Extract structured data from unstructured text",
        category: "extraction",
        version: "1.0",
        recommended_model: "sonnet",
        parameters: [
          {
            name: "input_text",
            type: "string",
            required: true,
            description: "The text to extract data from",
          },
          {
            name: "schema",
            type: "object",
            required: true,
            description: "JSON schema defining expected output structure",
          },
        ],
        system_prompt: "You are a precise data extraction assistant...",
        user_prompt_template: "Extract the following from the text: {{schema}}...",
      },
    },
    curlExample: `curl -X GET "http://localhost:8080/v1/templates/extraction_v1"`,
  },
  {
    id: "templates-execute",
    method: "POST",
    path: "/v1/templates/{template_id}/execute",
    title: "Execute Template",
    description:
      "Execute a prompt template with provided parameters and optional model routing",
    category: "Templates",
    parameters: [
      {
        name: "template_id",
        in: "path",
        type: "string",
        required: true,
        description: "The template identifier",
      },
    ],
    requestBody: {
      contentType: "application/json",
      schema: {
        parameters: "object (required)",
        use_router: "boolean (optional, default: true)",
        model: "string (optional - overrides routing)",
        max_tokens: "integer (optional)",
        temperature: "float (optional)",
      },
      example: {
        parameters: {
          input_text: "John Smith, CEO of Acme Corp, signed the contract on January 15, 2024.",
          schema: {
            name: "string",
            title: "string",
            company: "string",
            date: "string",
          },
        },
        use_router: true,
      },
    },
    responseBody: {
      contentType: "application/json",
      schema: {
        content: "string",
        model_used: "string",
        template_id: "string",
        usage: "object",
        cost: "object",
      },
      example: {
        content: JSON.stringify(
          {
            name: "John Smith",
            title: "CEO",
            company: "Acme Corp",
            date: "2024-01-15",
          },
          null,
          2
        ),
        model_used: "claude-sonnet-4-20250514",
        template_id: "extraction_v1",
        usage: {
          input_tokens: 150,
          output_tokens: 45,
          total_tokens: 195,
        },
        cost: {
          input_cost: 0.00045,
          output_cost: 0.000675,
          total_cost: 0.001125,
        },
      },
    },
    curlExample: `curl -X POST "http://localhost:8080/v1/templates/extraction_v1/execute" \\
  -H "Content-Type: application/json" \\
  -d '{
    "parameters": {
      "input_text": "John Smith, CEO of Acme Corp...",
      "schema": {
        "name": "string",
        "title": "string",
        "company": "string"
      }
    },
    "use_router": true
  }'`,
  },
  {
    id: "evaluate-compare",
    method: "POST",
    path: "/v1/evaluate/compare",
    title: "Compare Models",
    description:
      "Compare outputs from multiple models for the same prompt using LLM-as-judge",
    category: "Evaluation",
    requestBody: {
      contentType: "application/json",
      schema: {
        prompt: "string (required)",
        system: "string (optional)",
        models: "array of strings (required)",
        criteria: "array of strings (optional)",
      },
      example: {
        prompt: "Explain quantum computing to a 10-year-old",
        system: "You are a patient teacher.",
        models: ["claude-3-haiku-20240307", "claude-sonnet-4-20250514"],
        criteria: ["clarity", "accuracy", "engagement"],
      },
    },
    responseBody: {
      contentType: "application/json",
      schema: {
        comparisons: "array of Comparison objects",
        winner: "string",
        reasoning: "string",
      },
      example: {
        comparisons: [
          {
            model: "claude-3-haiku-20240307",
            output: "Imagine a regular computer is like...",
            scores: { clarity: 8, accuracy: 7, engagement: 9 },
            cost: 0.0005,
          },
          {
            model: "claude-sonnet-4-20250514",
            output: "Let me explain quantum computing...",
            scores: { clarity: 9, accuracy: 9, engagement: 8 },
            cost: 0.002,
          },
        ],
        winner: "claude-sonnet-4-20250514",
        reasoning:
          "Sonnet provided more accurate explanation while maintaining good clarity",
      },
    },
    curlExample: `curl -X POST "http://localhost:8080/v1/evaluate/compare" \\
  -H "Content-Type: application/json" \\
  -d '{
    "prompt": "Explain quantum computing to a 10-year-old",
    "models": ["claude-3-haiku-20240307", "claude-sonnet-4-20250514"],
    "criteria": ["clarity", "accuracy", "engagement"]
  }'`,
  },
  {
    id: "usage-summary",
    method: "GET",
    path: "/v1/usage/summary",
    title: "Usage Summary",
    description: "Get aggregated usage statistics",
    category: "Analytics",
    parameters: [
      {
        name: "period",
        in: "query",
        type: "string",
        required: false,
        description: "Time period: day, week, month (default: week)",
      },
    ],
    responseBody: {
      contentType: "application/json",
      schema: {
        period: "string",
        total_requests: "integer",
        total_tokens: "integer",
        total_cost: "float",
        by_model: "object",
        by_task_type: "object",
      },
      example: {
        period: "week",
        total_requests: 1250,
        total_tokens: 2450000,
        total_cost: 12.45,
        by_model: {
          "claude-3-haiku-20240307": { requests: 800, cost: 2.5 },
          "claude-sonnet-4-20250514": { requests: 450, cost: 9.95 },
        },
        by_task_type: {
          extraction: { requests: 500, cost: 4.2 },
          classification: { requests: 400, cost: 1.8 },
          generation: { requests: 350, cost: 6.45 },
        },
      },
    },
    curlExample: `curl -X GET "http://localhost:8080/v1/usage/summary?period=week"`,
  },
  {
    id: "usage-costs",
    method: "GET",
    path: "/v1/usage/costs",
    title: "Cost Breakdown",
    description: "Get detailed cost breakdown with savings from routing",
    category: "Analytics",
    parameters: [
      {
        name: "period",
        in: "query",
        type: "string",
        required: false,
        description: "Time period: day, week, month (default: week)",
      },
    ],
    responseBody: {
      contentType: "application/json",
      schema: {
        period: "string",
        actual_cost: "float",
        projected_cost_without_routing: "float",
        savings: "float",
        savings_percentage: "float",
        breakdown: "array of objects",
      },
      example: {
        period: "week",
        actual_cost: 12.45,
        projected_cost_without_routing: 18.75,
        savings: 6.3,
        savings_percentage: 33.6,
        breakdown: [
          {
            date: "2024-01-15",
            cost: 1.8,
            requests: 180,
            avg_complexity: 0.35,
          },
          {
            date: "2024-01-16",
            cost: 2.1,
            requests: 195,
            avg_complexity: 0.42,
          },
        ],
      },
    },
    curlExample: `curl -X GET "http://localhost:8080/v1/usage/costs?period=month"`,
  },
];

const categories = [
  { id: "all", label: "All Endpoints", icon: null },
  { id: "Routing", label: "Routing", icon: Zap },
  { id: "Templates", label: "Templates", icon: FileCode2 },
  { id: "Evaluation", label: "Evaluation", icon: BarChart3 },
  { id: "Analytics", label: "Analytics", icon: BarChart3 },
  { id: "System", label: "System", icon: Heart },
];

const methodColors: Record<string, string> = {
  GET: "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400",
  POST: "bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-400",
  PUT: "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400",
  DELETE: "bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-400",
};

function EndpointCard({ endpoint }: { endpoint: Endpoint }) {
  const [expanded, setExpanded] = useState(false);
  const [copied, setCopied] = useState(false);

  const copyCode = async () => {
    await navigator.clipboard.writeText(endpoint.curlExample);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <Card>
      <CardHeader
        className="cursor-pointer"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <Badge className={methodColors[endpoint.method]}>
              {endpoint.method}
            </Badge>
            <code className="text-sm font-mono">{endpoint.path}</code>
          </div>
          {expanded ? (
            <ChevronDown className="h-5 w-5 text-muted-foreground" />
          ) : (
            <ChevronRight className="h-5 w-5 text-muted-foreground" />
          )}
        </div>
        <CardTitle className="text-base mt-2">{endpoint.title}</CardTitle>
        <CardDescription>{endpoint.description}</CardDescription>
      </CardHeader>

      {expanded && (
        <CardContent className="space-y-6 border-t pt-6">
          {/* Parameters */}
          {endpoint.parameters && endpoint.parameters.length > 0 && (
            <div>
              <h4 className="font-medium text-sm mb-3">Parameters</h4>
              <div className="space-y-2">
                {endpoint.parameters.map((param) => (
                  <div
                    key={param.name}
                    className="flex items-start gap-3 text-sm"
                  >
                    <code className="bg-muted px-2 py-1 rounded text-xs font-mono">
                      {param.name}
                    </code>
                    <Badge variant="outline" className="text-xs">
                      {param.in}
                    </Badge>
                    <span className="text-muted-foreground">
                      {param.type}
                      {param.required && (
                        <span className="text-red-500 ml-1">*</span>
                      )}
                    </span>
                    <span className="text-muted-foreground flex-1">
                      {param.description}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Request Body */}
          {endpoint.requestBody && (
            <div>
              <h4 className="font-medium text-sm mb-3">Request Body</h4>
              <div className="space-y-3">
                <div className="text-xs text-muted-foreground">
                  Content-Type: {endpoint.requestBody.contentType}
                </div>
                <div>
                  <p className="text-xs text-muted-foreground mb-2">Schema:</p>
                  <pre className="bg-muted p-3 rounded-lg text-xs overflow-x-auto">
                    {JSON.stringify(endpoint.requestBody.schema, null, 2)}
                  </pre>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground mb-2">Example:</p>
                  <pre className="bg-muted p-3 rounded-lg text-xs overflow-x-auto">
                    {JSON.stringify(endpoint.requestBody.example, null, 2)}
                  </pre>
                </div>
              </div>
            </div>
          )}

          {/* Response Body */}
          {endpoint.responseBody && (
            <div>
              <h4 className="font-medium text-sm mb-3">Response</h4>
              <div className="space-y-3">
                <div className="text-xs text-muted-foreground">
                  Content-Type: {endpoint.responseBody.contentType}
                </div>
                <div>
                  <p className="text-xs text-muted-foreground mb-2">Schema:</p>
                  <pre className="bg-muted p-3 rounded-lg text-xs overflow-x-auto">
                    {JSON.stringify(endpoint.responseBody.schema, null, 2)}
                  </pre>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground mb-2">Example:</p>
                  <pre className="bg-muted p-3 rounded-lg text-xs overflow-x-auto">
                    {JSON.stringify(endpoint.responseBody.example, null, 2)}
                  </pre>
                </div>
              </div>
            </div>
          )}

          {/* cURL Example */}
          <div>
            <div className="flex items-center justify-between mb-3">
              <h4 className="font-medium text-sm">cURL Example</h4>
              <Button
                variant="ghost"
                size="sm"
                onClick={copyCode}
                className="h-8"
              >
                {copied ? (
                  <>
                    <Check className="h-4 w-4 mr-1" />
                    Copied
                  </>
                ) : (
                  <>
                    <Copy className="h-4 w-4 mr-1" />
                    Copy
                  </>
                )}
              </Button>
            </div>
            <SimpleCode code={endpoint.curlExample} language="bash" />
          </div>
        </CardContent>
      )}
    </Card>
  );
}

export default function ApiReferencePage() {
  const [selectedCategory, setSelectedCategory] = useState("all");

  const filteredEndpoints =
    selectedCategory === "all"
      ? endpoints
      : endpoints.filter((e) => e.category === selectedCategory);

  return (
    <div className="flex flex-col">
      <Header
        title="API Reference"
        description="Complete documentation for the CPA REST API"
      />

      <div className="flex-1 p-6 space-y-6 max-w-5xl">
        {/* Base URL */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Base URL</CardTitle>
            <CardDescription>
              All API requests should be made to this base URL
            </CardDescription>
          </CardHeader>
          <CardContent>
            <code className="bg-muted px-3 py-2 rounded-lg text-sm font-mono block">
              http://localhost:8080
            </code>
            <p className="text-xs text-muted-foreground mt-2">
              Configure via <code className="bg-muted px-1 rounded">NEXT_PUBLIC_API_URL</code> environment variable
            </p>
          </CardContent>
        </Card>

        {/* Authentication Note */}
        <Card className="border-yellow-200 dark:border-yellow-900/50 bg-yellow-50/50 dark:bg-yellow-900/10">
          <CardContent className="pt-6">
            <div className="flex gap-3">
              <div className="text-yellow-600 dark:text-yellow-500">
                <Zap className="h-5 w-5" />
              </div>
              <div>
                <p className="font-medium text-sm">Authentication</p>
                <p className="text-sm text-muted-foreground mt-1">
                  The CPA API currently runs without authentication for local development.
                  For production deployments, configure API key authentication via the{" "}
                  <code className="bg-muted px-1 rounded">ANTHROPIC_API_KEY</code> environment
                  variable on the backend.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Category Filter */}
        <div className="flex flex-wrap gap-2">
          {categories.map((cat) => (
            <Button
              key={cat.id}
              variant={selectedCategory === cat.id ? "default" : "outline"}
              size="sm"
              onClick={() => setSelectedCategory(cat.id)}
              className="gap-2"
            >
              {cat.icon && <cat.icon className="h-4 w-4" />}
              {cat.label}
            </Button>
          ))}
        </div>

        {/* Endpoints */}
        <div className="space-y-4">
          {filteredEndpoints.map((endpoint) => (
            <EndpointCard key={endpoint.id} endpoint={endpoint} />
          ))}
        </div>

        {/* Response Codes */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Response Codes</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div className="flex items-center gap-3 text-sm">
                <Badge className="bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400">
                  200
                </Badge>
                <span>Success - Request completed successfully</span>
              </div>
              <div className="flex items-center gap-3 text-sm">
                <Badge className="bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400">
                  400
                </Badge>
                <span>Bad Request - Invalid parameters or request body</span>
              </div>
              <div className="flex items-center gap-3 text-sm">
                <Badge className="bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400">
                  404
                </Badge>
                <span>Not Found - Resource does not exist</span>
              </div>
              <div className="flex items-center gap-3 text-sm">
                <Badge className="bg-orange-100 text-orange-800 dark:bg-orange-900/30 dark:text-orange-400">
                  429
                </Badge>
                <span>Rate Limited - Too many requests</span>
              </div>
              <div className="flex items-center gap-3 text-sm">
                <Badge className="bg-red-100 text-red-800 dark:bg-red-900/30 dark:text-red-400">
                  500
                </Badge>
                <span>Server Error - Internal error occurred</span>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Error Response Format */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Error Response Format</CardTitle>
            <CardDescription>
              All errors return a consistent JSON structure
            </CardDescription>
          </CardHeader>
          <CardContent>
            <SimpleCode
              code={`{
  "error": {
    "code": "invalid_parameter",
    "message": "The 'prompt' field is required",
    "details": {
      "field": "prompt",
      "reason": "missing"
    }
  }
}`}
              language="json"
            />
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
