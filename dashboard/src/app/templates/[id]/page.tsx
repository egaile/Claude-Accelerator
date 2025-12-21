"use client";

import { useState, useRef } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { Header } from "@/components/layout/header";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Slider } from "@/components/ui/slider";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Separator } from "@/components/ui/separator";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import { useTemplate, useExecuteTemplate, useRenderTemplate } from "@/lib/hooks/use-api";
import { ModelBadge } from "@/components/shared/model-badge";
import {
  Play,
  Eye,
  FileCode2,
  ChevronDown,
  Loader2,
  CheckCircle2,
  Clock,
  Coins,
  Zap,
  Copy,
  Check,
  Code2,
  Pencil,
  Upload,
  File,
} from "lucide-react";
import { toast } from "sonner";
import type { TemplateExecuteResponse, TemplateRenderResponse } from "@/types";
import { CodeSnippet } from "@/components/shared/code-snippet";
import { generateTemplateExecutionCode } from "@/lib/code-generators";
import { extractTextFromFile } from "@/lib/api";

const MODELS = [
  { id: "router", label: "Use Router (Auto)" },
  { id: "claude-3-haiku-20240307", label: "Haiku" },
  { id: "claude-sonnet-4-20250514", label: "Sonnet" },
  { id: "claude-opus-4-20250514", label: "Opus" },
];

export default function TemplateDetailPage() {
  const params = useParams();
  const templateId = params.id as string;

  const { data: template, isLoading } = useTemplate(templateId);
  const executeMutation = useExecuteTemplate();
  const renderMutation = useRenderTemplate();

  const [parameters, setParameters] = useState<Record<string, unknown>>({});
  const [useRouter, setUseRouter] = useState(true);
  const [modelOverride, setModelOverride] = useState("router");
  const [maxTokens, setMaxTokens] = useState(1024);
  const [temperature, setTemperature] = useState(1.0);
  const [result, setResult] = useState<TemplateExecuteResponse | null>(null);
  const [preview, setPreview] = useState<TemplateRenderResponse | null>(null);
  const [copied, setCopied] = useState(false);
  const [showRouting, setShowRouting] = useState(false);
  const [showPrompts, setShowPrompts] = useState(false);
  const [showIntegration, setShowIntegration] = useState(false);
  const [uploadingParam, setUploadingParam] = useState<string | null>(null);
  const fileInputRefs = useRef<Record<string, HTMLInputElement | null>>({});

  // Initialize parameters with defaults
  const initializeParams = () => {
    if (template?.parameters) {
      const defaults: Record<string, unknown> = {};
      template.parameters.forEach((param) => {
        if (param.default !== undefined) {
          defaults[param.name] = param.default;
        } else if (param.type === "boolean") {
          defaults[param.name] = false;
        } else if (param.type === "list") {
          defaults[param.name] = [];
        } else if (param.type === "object") {
          defaults[param.name] = {};
        } else {
          defaults[param.name] = "";
        }
      });
      setParameters((prev) => ({ ...defaults, ...prev }));
    }
  };

  // Initialize on template load
  if (template && Object.keys(parameters).length === 0) {
    initializeParams();
  }

  const handleExecute = async () => {
    try {
      const response = await executeMutation.mutateAsync({
        id: templateId,
        data: {
          parameters,
          use_router: useRouter,
          model_override: useRouter ? undefined : modelOverride,
          max_tokens: maxTokens,
          temperature,
        },
      });
      setResult(response);
      toast.success("Template executed successfully");
    } catch (error) {
      toast.error("Failed to execute template");
    }
  };

  const handlePreview = async () => {
    try {
      const response = await renderMutation.mutateAsync({
        id: templateId,
        data: { parameters },
      });
      setPreview(response);
    } catch (error) {
      toast.error("Failed to preview template");
    }
  };

  const handleCopy = async () => {
    if (result?.content) {
      await navigator.clipboard.writeText(result.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleFileUpload = async (paramName: string, file: globalThis.File) => {
    setUploadingParam(paramName);
    try {
      const response = await extractTextFromFile(file);
      setParameters((p) => ({ ...p, [paramName]: response.text }));
      toast.success(
        `Extracted ${response.word_count.toLocaleString()} words from ${response.filename}`
      );
    } catch (error) {
      toast.error(
        error instanceof Error ? error.message : "Failed to extract text from file"
      );
    } finally {
      setUploadingParam(null);
    }
  };

  const formatCurrency = (value: number) =>
    new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: 6,
    }).format(value);

  if (isLoading) {
    return (
      <div className="flex flex-col">
        <Header title="Loading..." />
        <div className="flex-1 p-6">
          <Skeleton className="h-96 w-full" />
        </div>
      </div>
    );
  }

  if (!template) {
    return (
      <div className="flex flex-col">
        <Header title="Template Not Found" />
        <div className="flex-1 p-6">
          <p className="text-muted-foreground">
            The requested template could not be found.
          </p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col">
      <Header
        title={template.metadata.name}
        description={template.metadata.description}
      />

      <div className="flex-1 p-6">
        <div className="grid gap-6 lg:grid-cols-2">
          {/* Left Column - Parameters */}
          <div className="space-y-6">
            {/* Template Info */}
            <Card>
              <CardHeader>
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <FileCode2 className="h-5 w-5 text-primary" />
                    <CardTitle className="text-base">Template Info</CardTitle>
                  </div>
                  <Link href={`/templates/${templateId}/edit`}>
                    <Button variant="ghost" size="sm">
                      <Pencil className="h-4 w-4 mr-1" />
                      Edit
                    </Button>
                  </Link>
                </div>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">
                    Category
                  </span>
                  <Badge variant="outline">{template.metadata.category}</Badge>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">
                    Recommended Model
                  </span>
                  <ModelBadge model={template.metadata.recommended_model} />
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">Version</span>
                  <span className="text-sm font-mono">
                    {template.metadata.version}
                  </span>
                </div>
              </CardContent>
            </Card>

            {/* Parameters Form */}
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Parameters</CardTitle>
                <CardDescription>
                  Fill in the template parameters
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {template.parameters.map((param) => (
                  <div key={param.name} className="space-y-2">
                    <Label htmlFor={param.name}>
                      {param.name}
                      {param.required && (
                        <span className="text-red-500 ml-1">*</span>
                      )}
                    </Label>
                    {param.description && (
                      <p className="text-xs text-muted-foreground">
                        {param.description}
                      </p>
                    )}

                    {param.type === "enum" && param.options ? (
                      <Select
                        value={parameters[param.name] as string}
                        onValueChange={(v) =>
                          setParameters((p) => ({ ...p, [param.name]: v }))
                        }
                      >
                        <SelectTrigger id={param.name}>
                          <SelectValue />
                        </SelectTrigger>
                        <SelectContent>
                          {param.options.map((opt) => (
                            <SelectItem key={opt} value={opt}>
                              {opt}
                            </SelectItem>
                          ))}
                        </SelectContent>
                      </Select>
                    ) : param.type === "boolean" ? (
                      <div className="flex items-center gap-2">
                        <Switch
                          id={param.name}
                          checked={parameters[param.name] as boolean}
                          onCheckedChange={(v) =>
                            setParameters((p) => ({ ...p, [param.name]: v }))
                          }
                        />
                        <Label htmlFor={param.name} className="text-sm">
                          {parameters[param.name] ? "Yes" : "No"}
                        </Label>
                      </div>
                    ) : param.type === "list" || param.type === "object" ? (
                      <Textarea
                        id={param.name}
                        value={JSON.stringify(parameters[param.name] ?? (param.type === "list" ? [] : {}), null, 2)}
                        onChange={(e) => {
                          try {
                            const parsed = JSON.parse(e.target.value);
                            setParameters((p) => ({
                              ...p,
                              [param.name]: parsed,
                            }));
                          } catch {
                            // Keep raw string while editing
                          }
                        }}
                        className="font-mono text-sm"
                        rows={4}
                      />
                    ) : (
                      <div className="space-y-2">
                        <div className="flex items-center gap-2">
                          <Textarea
                            id={param.name}
                            value={(parameters[param.name] as string) ?? ""}
                            onChange={(e) =>
                              setParameters((p) => ({
                                ...p,
                                [param.name]: e.target.value,
                              }))
                            }
                            rows={4}
                            className="flex-1"
                            placeholder="Enter text or upload a file..."
                          />
                        </div>
                        <div className="flex items-center gap-2">
                          <input
                            type="file"
                            ref={(el) => { fileInputRefs.current[param.name] = el; }}
                            className="hidden"
                            accept=".pdf,.txt,.md,.csv,.json"
                            onChange={(e) => {
                              const file = e.target.files?.[0];
                              if (file) {
                                handleFileUpload(param.name, file);
                                e.target.value = "";
                              }
                            }}
                          />
                          <Button
                            type="button"
                            variant="outline"
                            size="sm"
                            disabled={uploadingParam === param.name}
                            onClick={() => fileInputRefs.current[param.name]?.click()}
                          >
                            {uploadingParam === param.name ? (
                              <>
                                <Loader2 className="h-3 w-3 animate-spin mr-1" />
                                Extracting...
                              </>
                            ) : (
                              <>
                                <Upload className="h-3 w-3 mr-1" />
                                Upload file
                              </>
                            )}
                          </Button>
                          <span className="text-xs text-muted-foreground">
                            PDF, TXT, MD, CSV, JSON
                          </span>
                        </div>
                      </div>
                    )}
                  </div>
                ))}
              </CardContent>
            </Card>

            {/* Execution Options */}
            <Card>
              <CardHeader>
                <CardTitle className="text-base">Execution Options</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="flex items-center justify-between">
                  <div>
                    <Label htmlFor="use-router">Use Intelligent Routing</Label>
                    <p className="text-xs text-muted-foreground">
                      Auto-select the optimal model
                    </p>
                  </div>
                  <Switch
                    id="use-router"
                    checked={useRouter}
                    onCheckedChange={setUseRouter}
                  />
                </div>

                {!useRouter && (
                  <div className="space-y-2">
                    <Label htmlFor="model">Model Override</Label>
                    <Select value={modelOverride} onValueChange={setModelOverride}>
                      <SelectTrigger id="model">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {MODELS.filter((m) => m.id !== "router").map((model) => (
                          <SelectItem key={model.id} value={model.id}>
                            {model.label}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                )}

                <Separator />

                <div className="space-y-2">
                  <Label>Max Tokens: {maxTokens}</Label>
                  <Slider
                    value={[maxTokens]}
                    onValueChange={([v]) => setMaxTokens(v)}
                    min={50}
                    max={4000}
                    step={50}
                  />
                </div>

                <div className="space-y-2">
                  <Label>Temperature: {temperature.toFixed(1)}</Label>
                  <Slider
                    value={[temperature * 10]}
                    onValueChange={([v]) => setTemperature(v / 10)}
                    min={0}
                    max={20}
                    step={1}
                  />
                </div>
              </CardContent>
            </Card>

            {/* Action Buttons */}
            <div className="flex gap-3">
              <Button
                variant="outline"
                className="flex-1"
                onClick={handlePreview}
                disabled={renderMutation.isPending}
              >
                {renderMutation.isPending ? (
                  <Loader2 className="h-4 w-4 animate-spin mr-2" />
                ) : (
                  <Eye className="h-4 w-4 mr-2" />
                )}
                Preview
              </Button>
              <Button
                className="flex-1"
                onClick={handleExecute}
                disabled={executeMutation.isPending}
              >
                {executeMutation.isPending ? (
                  <Loader2 className="h-4 w-4 animate-spin mr-2" />
                ) : (
                  <Play className="h-4 w-4 mr-2" />
                )}
                Execute
              </Button>
            </div>
          </div>

          {/* Right Column - Results */}
          <div className="space-y-6">
            {/* Preview */}
            {preview && (
              <Card>
                <CardHeader>
                  <CardTitle className="text-base">Preview</CardTitle>
                </CardHeader>
                <CardContent>
                  <Tabs defaultValue="system">
                    <TabsList>
                      <TabsTrigger value="system">System Prompt</TabsTrigger>
                      <TabsTrigger value="user">User Prompt</TabsTrigger>
                    </TabsList>
                    <TabsContent value="system">
                      <pre className="whitespace-pre-wrap text-sm bg-muted p-4 rounded-lg overflow-auto max-h-64">
                        {preview.system_prompt}
                      </pre>
                    </TabsContent>
                    <TabsContent value="user">
                      <pre className="whitespace-pre-wrap text-sm bg-muted p-4 rounded-lg overflow-auto max-h-64">
                        {preview.user_prompt}
                      </pre>
                    </TabsContent>
                  </Tabs>
                </CardContent>
              </Card>
            )}

            {/* Result */}
            {result && (
              <Card>
                <CardHeader>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <CheckCircle2 className="h-5 w-5 text-green-500" />
                      <CardTitle className="text-base">Result</CardTitle>
                    </div>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={handleCopy}
                    >
                      {copied ? (
                        <Check className="h-4 w-4 text-green-500" />
                      ) : (
                        <Copy className="h-4 w-4" />
                      )}
                    </Button>
                  </div>
                </CardHeader>
                <CardContent className="space-y-4">
                  {/* Metrics */}
                  <div className="grid grid-cols-4 gap-4">
                    <div className="text-center">
                      <ModelBadge model={result.model_used} />
                      <p className="text-xs text-muted-foreground mt-1">
                        Model
                      </p>
                    </div>
                    <div className="text-center">
                      <div className="flex items-center justify-center gap-1">
                        <Clock className="h-4 w-4 text-muted-foreground" />
                        <span className="font-medium">{result.latency_ms}ms</span>
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">
                        Latency
                      </p>
                    </div>
                    <div className="text-center">
                      <div className="flex items-center justify-center gap-1">
                        <Zap className="h-4 w-4 text-muted-foreground" />
                        <span className="font-medium">
                          {result.usage.total_tokens}
                        </span>
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">
                        Tokens
                      </p>
                    </div>
                    <div className="text-center">
                      <div className="flex items-center justify-center gap-1">
                        <Coins className="h-4 w-4 text-muted-foreground" />
                        <span className="font-medium">
                          {formatCurrency(result.cost.total_cost)}
                        </span>
                      </div>
                      <p className="text-xs text-muted-foreground mt-1">
                        Cost
                      </p>
                    </div>
                  </div>

                  <Separator />

                  {/* Content */}
                  <div className="prose prose-sm dark:prose-invert max-w-none">
                    <pre className="whitespace-pre-wrap bg-muted p-4 rounded-lg overflow-auto max-h-96">
                      {result.content}
                    </pre>
                  </div>

                  {/* Routing Decision */}
                  {result.routing_decision && (
                    <Collapsible open={showRouting} onOpenChange={setShowRouting}>
                      <CollapsibleTrigger asChild>
                        <Button variant="ghost" className="w-full justify-between">
                          <span>Routing Decision</span>
                          <ChevronDown
                            className={`h-4 w-4 transition-transform ${
                              showRouting ? "rotate-180" : ""
                            }`}
                          />
                        </Button>
                      </CollapsibleTrigger>
                      <CollapsibleContent>
                        <div className="mt-2 space-y-2 bg-muted p-4 rounded-lg text-sm">
                          <div className="flex justify-between">
                            <span className="text-muted-foreground">
                              Complexity Score
                            </span>
                            <Badge>
                              {(
                                result.routing_decision.complexity_score * 100
                              ).toFixed(0)}
                              %
                            </Badge>
                          </div>
                          <div className="flex justify-between">
                            <span className="text-muted-foreground">
                              Task Type
                            </span>
                            <Badge variant="outline">
                              {result.routing_decision.task_type}
                            </Badge>
                          </div>
                          <div>
                            <span className="text-muted-foreground">
                              Reasoning
                            </span>
                            <p className="mt-1">
                              {result.routing_decision.reasoning}
                            </p>
                          </div>
                        </div>
                      </CollapsibleContent>
                    </Collapsible>
                  )}

                  {/* Rendered Prompts */}
                  <Collapsible open={showPrompts} onOpenChange={setShowPrompts}>
                    <CollapsibleTrigger asChild>
                      <Button variant="ghost" className="w-full justify-between">
                        <span>Rendered Prompts</span>
                        <ChevronDown
                          className={`h-4 w-4 transition-transform ${
                            showPrompts ? "rotate-180" : ""
                          }`}
                        />
                      </Button>
                    </CollapsibleTrigger>
                    <CollapsibleContent>
                      <Tabs defaultValue="system" className="mt-2">
                        <TabsList>
                          <TabsTrigger value="system">System</TabsTrigger>
                          <TabsTrigger value="user">User</TabsTrigger>
                        </TabsList>
                        <TabsContent value="system">
                          <pre className="whitespace-pre-wrap text-xs bg-muted p-4 rounded-lg overflow-auto max-h-48">
                            {result.rendered_system_prompt}
                          </pre>
                        </TabsContent>
                        <TabsContent value="user">
                          <pre className="whitespace-pre-wrap text-xs bg-muted p-4 rounded-lg overflow-auto max-h-48">
                            {result.rendered_user_prompt}
                          </pre>
                        </TabsContent>
                      </Tabs>
                    </CollapsibleContent>
                  </Collapsible>

                  {/* Integration Code */}
                  <Collapsible open={showIntegration} onOpenChange={setShowIntegration}>
                    <CollapsibleTrigger asChild>
                      <Button variant="ghost" className="w-full justify-between">
                        <div className="flex items-center gap-2">
                          <Code2 className="h-4 w-4" />
                          <span>Integration Code</span>
                        </div>
                        <ChevronDown
                          className={`h-4 w-4 transition-transform ${
                            showIntegration ? "rotate-180" : ""
                          }`}
                        />
                      </Button>
                    </CollapsibleTrigger>
                    <CollapsibleContent className="mt-2">
                      <CodeSnippet
                        config={generateTemplateExecutionCode(
                          templateId,
                          parameters,
                          {
                            useRouter,
                            modelOverride: useRouter ? undefined : modelOverride,
                            maxTokens,
                            temperature,
                          }
                        )}
                        title="Execute this template via API"
                        showTitle={false}
                      />
                    </CollapsibleContent>
                  </Collapsible>
                </CardContent>
              </Card>
            )}

            {/* Empty State */}
            {!result && !preview && (
              <Card className="flex flex-col items-center justify-center py-12">
                <FileCode2 className="h-12 w-12 text-muted-foreground mb-4" />
                <h3 className="text-lg font-medium">No results yet</h3>
                <p className="text-sm text-muted-foreground text-center max-w-sm mt-2">
                  Fill in the parameters and click Execute to see the results,
                  or click Preview to see the rendered prompts.
                </p>
              </Card>
            )}

            {/* Integration Code - Always visible */}
            <Card>
              <CardHeader className="py-3">
                <div className="flex items-center gap-2">
                  <Code2 className="h-4 w-4 text-primary" />
                  <CardTitle className="text-sm">API Integration</CardTitle>
                </div>
                <CardDescription className="text-xs">
                  Use this code to integrate the template in your application
                </CardDescription>
              </CardHeader>
              <CardContent className="pt-0">
                <CodeSnippet
                  config={generateTemplateExecutionCode(
                    templateId,
                    parameters,
                    {
                      useRouter,
                      modelOverride: useRouter ? undefined : modelOverride,
                      maxTokens,
                      temperature,
                    }
                  )}
                  showTitle={false}
                />
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}
