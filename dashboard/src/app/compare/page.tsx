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
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import { Slider } from "@/components/ui/slider";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Checkbox } from "@/components/ui/checkbox";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useCompareModels } from "@/lib/hooks/use-api";
import { ModelBadge, getModelColor } from "@/components/shared/model-badge";
import { BarChart } from "@/components/charts/bar-chart";
import {
  GitCompare,
  Play,
  Loader2,
  Trophy,
  Clock,
  Coins,
  Zap,
  Star,
  Copy,
} from "lucide-react";
import { toast } from "sonner";
import type { ModelCompareResponse } from "@/types";

const AVAILABLE_MODELS = [
  { id: "claude-3-haiku-20240307", label: "Haiku", tier: "haiku" },
  { id: "claude-sonnet-4-20250514", label: "Sonnet", tier: "sonnet" },
  { id: "claude-opus-4-20250514", label: "Opus", tier: "opus" },
];

const EXAMPLE_PROMPTS = [
  {
    title: "Simple Classification",
    prompt: "Is the following review positive or negative? 'The product was amazing!'",
    expected: "Haiku - Simple binary classification",
  },
  {
    title: "Code Generation",
    prompt: "Write a Python function to find the nth Fibonacci number using memoization.",
    expected: "Sonnet - Moderate coding task",
  },
  {
    title: "Complex Analysis",
    prompt: "Analyze the trade-offs between microservices and monolithic architectures for a fintech startup. Consider scalability, maintainability, compliance, and deployment complexity.",
    expected: "Opus - Complex reasoning required",
  },
];

export default function ComparePage() {
  const [prompt, setPrompt] = useState("");
  const [systemPrompt, setSystemPrompt] = useState("");
  const [selectedModels, setSelectedModels] = useState<string[]>([
    "claude-3-haiku-20240307",
    "claude-sonnet-4-20250514",
  ]);
  const [maxTokens, setMaxTokens] = useState(1024);
  const [temperature, setTemperature] = useState(1.0);
  const [enableEvaluation, setEnableEvaluation] = useState(true);
  const [result, setResult] = useState<ModelCompareResponse | null>(null);

  const compareMutation = useCompareModels();

  const handleModelToggle = (modelId: string) => {
    setSelectedModels((prev) =>
      prev.includes(modelId)
        ? prev.filter((m) => m !== modelId)
        : [...prev, modelId]
    );
  };

  const handleCompare = async () => {
    if (!prompt.trim()) {
      toast.error("Please enter a prompt");
      return;
    }
    if (selectedModels.length < 2) {
      toast.error("Please select at least 2 models to compare");
      return;
    }

    try {
      const response = await compareMutation.mutateAsync({
        prompt,
        models: selectedModels,
        system_prompt: systemPrompt || undefined,
        max_tokens: maxTokens,
        temperature,
        evaluate: enableEvaluation,
      });
      setResult(response);
      toast.success("Comparison completed");
    } catch (error) {
      toast.error("Comparison failed");
    }
  };

  const handleExampleClick = (example: (typeof EXAMPLE_PROMPTS)[0]) => {
    setPrompt(example.prompt);
  };

  const formatCurrency = (value: number) =>
    new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: 6,
    }).format(value);

  // Prepare chart data
  const latencyChartData =
    result?.responses.map((r) => ({
      name: r.model.includes("haiku")
        ? "Haiku"
        : r.model.includes("sonnet")
        ? "Sonnet"
        : "Opus",
      value: r.latency_ms,
      color: getModelColor(r.model),
    })) ?? [];

  const costChartData =
    result?.responses.map((r) => ({
      name: r.model.includes("haiku")
        ? "Haiku"
        : r.model.includes("sonnet")
        ? "Sonnet"
        : "Opus",
      value: r.cost?.total_cost ?? 0,
      color: getModelColor(r.model),
    })) ?? [];

  return (
    <div className="flex flex-col">
      <Header
        title="Model Comparison"
        description="Compare outputs across different Claude models"
      />

      <div className="flex-1 p-6">
        <Tabs defaultValue="models" className="space-y-6">
          <TabsList>
            <TabsTrigger value="models">Compare Models</TabsTrigger>
            <TabsTrigger value="prompts" disabled>
              Compare Prompts (Coming Soon)
            </TabsTrigger>
          </TabsList>

          <TabsContent value="models" className="space-y-6">
            <div className="grid gap-6 lg:grid-cols-2">
              {/* Left Column - Input */}
              <div className="space-y-6">
                {/* Prompt Input */}
                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">Prompt</CardTitle>
                    <CardDescription>
                      Enter the prompt to test across models
                    </CardDescription>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="space-y-2">
                      <Label htmlFor="prompt">User Prompt</Label>
                      <p className="text-xs text-muted-foreground">
                        The main question or task you want the model to respond to
                      </p>
                      <Textarea
                        id="prompt"
                        placeholder="Enter your prompt here..."
                        value={prompt}
                        onChange={(e) => setPrompt(e.target.value)}
                        rows={6}
                      />
                    </div>

                    <div className="space-y-2">
                      <Label htmlFor="system">System Prompt (Optional)</Label>
                      <p className="text-xs text-muted-foreground">
                        Instructions that define how the model should behave (e.g., persona, tone, constraints)
                      </p>
                      <Textarea
                        id="system"
                        placeholder="e.g., You are a helpful assistant that responds concisely..."
                        value={systemPrompt}
                        onChange={(e) => setSystemPrompt(e.target.value)}
                        rows={3}
                      />
                    </div>
                  </CardContent>
                </Card>

                {/* Model Selection */}
                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">Models</CardTitle>
                    <CardDescription>
                      Select 2 or more models to compare
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {AVAILABLE_MODELS.map((model) => (
                        <div
                          key={model.id}
                          className="flex items-center justify-between rounded-lg border p-3"
                        >
                          <div className="flex items-center gap-3">
                            <Checkbox
                              id={model.id}
                              checked={selectedModels.includes(model.id)}
                              onCheckedChange={() => handleModelToggle(model.id)}
                            />
                            <Label
                              htmlFor={model.id}
                              className="cursor-pointer"
                            >
                              {model.label}
                            </Label>
                          </div>
                          <ModelBadge model={model.id} />
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>

                {/* Options */}
                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">Options</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-4">
                    <div className="flex items-center justify-between">
                      <div>
                        <Label htmlFor="eval">Enable Evaluation</Label>
                        <p className="text-xs text-muted-foreground">
                          Use LLM-as-judge to score responses
                        </p>
                      </div>
                      <Switch
                        id="eval"
                        checked={enableEvaluation}
                        onCheckedChange={setEnableEvaluation}
                      />
                    </div>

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

                {/* Compare Button */}
                <Button
                  className="w-full"
                  size="lg"
                  onClick={handleCompare}
                  disabled={
                    compareMutation.isPending || selectedModels.length < 2
                  }
                >
                  {compareMutation.isPending ? (
                    <Loader2 className="h-4 w-4 animate-spin mr-2" />
                  ) : (
                    <GitCompare className="h-4 w-4 mr-2" />
                  )}
                  Compare Models
                </Button>

                {/* Example Prompts */}
                <Card>
                  <CardHeader>
                    <CardTitle className="text-base">Example Prompts</CardTitle>
                  </CardHeader>
                  <CardContent className="space-y-3">
                    {EXAMPLE_PROMPTS.map((example, i) => (
                      <div
                        key={i}
                        className="rounded-lg border p-3 space-y-2"
                      >
                        <div className="flex items-center justify-between">
                          <span className="font-medium text-sm">{example.title}</span>
                          <div className="flex gap-1">
                            <Button
                              variant="ghost"
                              size="icon"
                              className="h-7 w-7"
                              onClick={() => {
                                navigator.clipboard.writeText(example.prompt);
                                toast.success("Copied to clipboard");
                              }}
                              title="Copy prompt"
                            >
                              <Copy className="h-3.5 w-3.5" />
                            </Button>
                            <Button
                              variant="ghost"
                              size="sm"
                              className="h-7 px-2 text-xs"
                              onClick={() => handleExampleClick(example)}
                            >
                              Use
                            </Button>
                          </div>
                        </div>
                        <p className="text-xs text-muted-foreground whitespace-pre-wrap select-all">
                          {example.prompt}
                        </p>
                      </div>
                    ))}
                  </CardContent>
                </Card>
              </div>

              {/* Right Column - Results */}
              <div className="space-y-6">
                {result ? (
                  <>
                    {/* Winner */}
                    <Card className="border-yellow-200 bg-yellow-50 dark:border-yellow-900 dark:bg-yellow-900/20">
                      <CardHeader>
                        <div className="flex items-center gap-2">
                          <Trophy className="h-5 w-5 text-yellow-600 dark:text-yellow-400" />
                          <CardTitle className="text-base text-yellow-700 dark:text-yellow-300">
                            Winner: <ModelBadge model={result.winner} />
                          </CardTitle>
                        </div>
                      </CardHeader>
                      <CardContent>
                        <p className="text-sm text-yellow-700 dark:text-yellow-300">
                          {result.winner_reasoning}
                        </p>
                      </CardContent>
                    </Card>

                    {/* Charts */}
                    <div className="grid gap-4 md:grid-cols-2">
                      <BarChart
                        title="Latency (ms)"
                        data={latencyChartData}
                        height={200}
                        formatValue={(v) => `${v}ms`}
                      />
                      <BarChart
                        title="Cost"
                        data={costChartData}
                        height={200}
                        formatValue={(v) => formatCurrency(v)}
                      />
                    </div>

                    {/* Response Cards */}
                    {result.responses.map((response) => (
                      <Card
                        key={response.model}
                        className={
                          response.model === result.winner
                            ? "border-yellow-300 dark:border-yellow-700"
                            : ""
                        }
                      >
                        <CardHeader>
                          <div className="flex items-center justify-between">
                            <div className="flex items-center gap-2">
                              <ModelBadge model={response.model} />
                              {response.model === result.winner && (
                                <Badge className="bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400">
                                  <Trophy className="h-3 w-3 mr-1" />
                                  Winner
                                </Badge>
                              )}
                            </div>
                            {response.evaluation_score !== undefined && (
                              <Badge variant="outline" className="gap-1">
                                <Star className="h-3 w-3" />
                                {(response.evaluation_score * 100).toFixed(0)}%
                              </Badge>
                            )}
                          </div>
                        </CardHeader>
                        <CardContent className="space-y-4">
                          {/* Metrics */}
                          <div className="flex gap-4 text-sm">
                            <div className="flex items-center gap-1">
                              <Clock className="h-4 w-4 text-muted-foreground" />
                              <span>{response.latency_ms ?? 0}ms</span>
                            </div>
                            <div className="flex items-center gap-1">
                              <Zap className="h-4 w-4 text-muted-foreground" />
                              <span>{response.usage?.total_tokens ?? 0} tokens</span>
                            </div>
                            <div className="flex items-center gap-1">
                              <Coins className="h-4 w-4 text-muted-foreground" />
                              <span>
                                {formatCurrency(response.cost?.total_cost ?? 0)}
                              </span>
                            </div>
                          </div>

                          {/* Content */}
                          <pre className="whitespace-pre-wrap text-sm bg-muted p-4 rounded-lg overflow-auto max-h-64">
                            {response.content}
                          </pre>

                          {/* Evaluation */}
                          {response.evaluation_assessment && (
                            <div className="text-sm text-muted-foreground">
                              <strong>Evaluation:</strong>{" "}
                              {response.evaluation_assessment}
                            </div>
                          )}
                        </CardContent>
                      </Card>
                    ))}
                  </>
                ) : (
                  <Card className="flex flex-col items-center justify-center py-16">
                    <GitCompare className="h-12 w-12 text-muted-foreground mb-4" />
                    <h3 className="text-lg font-medium">No comparison yet</h3>
                    <p className="text-sm text-muted-foreground text-center max-w-sm mt-2">
                      Enter a prompt and select models to compare their outputs
                      side by side.
                    </p>
                  </Card>
                )}
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
