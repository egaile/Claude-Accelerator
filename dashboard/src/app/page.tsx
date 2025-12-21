"use client";

import { Header } from "@/components/layout/header";
import { StatsCard } from "@/components/shared/stats-card";
import { PieChart } from "@/components/charts/pie-chart";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import {
  useHealth,
  useUsageSummary,
  useModelDistribution,
} from "@/lib/hooks/use-api";
import {
  Activity,
  DollarSign,
  Timer,
  Zap,
  FileCode2,
  GitCompare,
  ArrowRight,
  BarChart3,
} from "lucide-react";
import Link from "next/link";
import { getModelColor } from "@/components/shared/model-badge";

export default function OverviewPage() {
  const { data: health, isLoading: healthLoading } = useHealth();
  const { data: usage, isLoading: usageLoading } = useUsageSummary(7);
  const { data: distribution, isLoading: distributionLoading } = useModelDistribution(7);

  // Format currency
  const formatCurrency = (value: number) =>
    new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: 4,
    }).format(value);

  // Format number
  const formatNumber = (value: number) =>
    new Intl.NumberFormat("en-US").format(value);

  // Calculate stats
  const totalRequests = usage?.total_requests ?? 0;
  const totalCost = usage?.total_cost ?? 0;
  const avgLatency =
    usage?.daily_breakdown && usage.daily_breakdown.length > 0
      ? Math.round(
          usage.daily_breakdown.reduce((sum, d) => sum + d.avg_latency_ms, 0) /
            usage.daily_breakdown.length
        )
      : 0;
  const totalTokens =
    usage?.daily_breakdown?.reduce(
      (sum, d) => sum + d.total_input_tokens + d.total_output_tokens,
      0
    ) ?? 0;

  // Prepare pie chart data
  const pieData = distribution?.distribution
    ? Object.entries(distribution.distribution).map(([model, count]) => ({
        name: model.includes("haiku")
          ? "Haiku"
          : model.includes("sonnet")
          ? "Sonnet"
          : model.includes("opus")
          ? "Opus"
          : model,
        value: count as number,
        color: getModelColor(model),
      }))
    : [];

  return (
    <div className="flex flex-col">
      <Header
        title="Dashboard Overview"
        description="Monitor your Claude API usage and performance"
      />

      <div className="flex-1 space-y-6 p-6">
        {/* Stats Grid */}
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <StatsCard
            title="Total Requests"
            value={formatNumber(totalRequests)}
            description="Last 7 days"
            icon={Activity}
            loading={usageLoading}
          />
          <StatsCard
            title="Total Cost"
            value={formatCurrency(totalCost)}
            description="Last 7 days"
            icon={DollarSign}
            loading={usageLoading}
          />
          <StatsCard
            title="Avg Latency"
            value={`${avgLatency}ms`}
            description="Last 7 days"
            icon={Timer}
            loading={usageLoading}
          />
          <StatsCard
            title="Total Tokens"
            value={formatNumber(totalTokens)}
            description="Last 7 days"
            icon={Zap}
            loading={usageLoading}
          />
        </div>

        {/* Charts and Quick Actions */}
        <div className="grid gap-6 lg:grid-cols-2">
          {/* Model Distribution */}
          <PieChart
            title="Model Distribution (7 days)"
            data={pieData}
            loading={distributionLoading}
            formatValue={(v) => `${v} requests`}
            height={250}
          />

          {/* Quick Actions */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base font-medium">Quick Actions</CardTitle>
              <CardDescription>
                Jump to common tasks and features
              </CardDescription>
            </CardHeader>
            <CardContent className="grid gap-3">
              <Link href="/templates">
                <Button variant="outline" className="w-full justify-between">
                  <span className="flex items-center gap-2">
                    <FileCode2 className="h-4 w-4" />
                    Browse Templates
                  </span>
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link href="/compare">
                <Button variant="outline" className="w-full justify-between">
                  <span className="flex items-center gap-2">
                    <GitCompare className="h-4 w-4" />
                    Compare Models
                  </span>
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link href="/costs">
                <Button variant="outline" className="w-full justify-between">
                  <span className="flex items-center gap-2">
                    <DollarSign className="h-4 w-4" />
                    View Cost Analytics
                  </span>
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
              <Link href="/analytics">
                <Button variant="outline" className="w-full justify-between">
                  <span className="flex items-center gap-2">
                    <BarChart3 className="h-4 w-4" />
                    Usage Analytics
                  </span>
                  <ArrowRight className="h-4 w-4" />
                </Button>
              </Link>
            </CardContent>
          </Card>
        </div>

        {/* Feature Cards */}
        <div className="grid gap-4 md:grid-cols-2">
          <Card>
            <CardHeader>
              <div className="flex items-center gap-2">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                  <Zap className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <CardTitle className="text-base">Intelligent Routing</CardTitle>
                  <CardDescription>Auto-select optimal model</CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                The model router analyzes task complexity and automatically
                selects the most cost-effective Claude model. Save up to 70% on
                API costs without sacrificing quality.
              </p>
              <div className="mt-4 flex gap-2">
                <Badge variant="secondary">Haiku: Simple tasks</Badge>
                <Badge variant="secondary">Sonnet: Balanced</Badge>
                <Badge variant="secondary">Opus: Complex</Badge>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div className="flex items-center gap-2">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                  <FileCode2 className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <CardTitle className="text-base">Prompt Templates</CardTitle>
                  <CardDescription>Pre-built, optimized prompts</CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                Use battle-tested prompt templates for common enterprise tasks:
                RAG Q&A, data extraction, classification, code review,
                summarization, and more.
              </p>
              <div className="mt-4 flex gap-2">
                <Badge variant="outline">RAG Q&A</Badge>
                <Badge variant="outline">Extraction</Badge>
                <Badge variant="outline">Classification</Badge>
              </div>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div className="flex items-center gap-2">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                  <DollarSign className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <CardTitle className="text-base">Cost Visibility</CardTitle>
                  <CardDescription>Track spend in real-time</CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                Monitor costs by model, task type, and template. Get daily
                breakdowns, monthly projections, and actionable insights to
                optimize your API spending.
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div className="flex items-center gap-2">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                  <GitCompare className="h-5 w-5 text-primary" />
                </div>
                <div>
                  <CardTitle className="text-base">Model Comparison</CardTitle>
                  <CardDescription>Evaluate & compare outputs</CardDescription>
                </div>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground">
                Compare model outputs side-by-side with automatic evaluation
                using LLM-as-judge. Test prompt variations and find the optimal
                model for each use case.
              </p>
            </CardContent>
          </Card>
        </div>

        {/* API Info */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-medium">API Endpoints</CardTitle>
            <CardDescription>
              Available endpoints for integration
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="rounded-lg border">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b bg-muted/50">
                    <th className="px-4 py-2 text-left font-medium">Method</th>
                    <th className="px-4 py-2 text-left font-medium">Endpoint</th>
                    <th className="px-4 py-2 text-left font-medium">Description</th>
                  </tr>
                </thead>
                <tbody>
                  <tr className="border-b">
                    <td className="px-4 py-2">
                      <Badge variant="secondary">POST</Badge>
                    </td>
                    <td className="px-4 py-2 font-mono text-xs">/v1/route</td>
                    <td className="px-4 py-2 text-muted-foreground">
                      Get model routing recommendation
                    </td>
                  </tr>
                  <tr className="border-b">
                    <td className="px-4 py-2">
                      <Badge variant="secondary">POST</Badge>
                    </td>
                    <td className="px-4 py-2 font-mono text-xs">/v1/complete</td>
                    <td className="px-4 py-2 text-muted-foreground">
                      Execute completion with auto-routing
                    </td>
                  </tr>
                  <tr className="border-b">
                    <td className="px-4 py-2">
                      <Badge>GET</Badge>
                    </td>
                    <td className="px-4 py-2 font-mono text-xs">/v1/templates</td>
                    <td className="px-4 py-2 text-muted-foreground">
                      List available templates
                    </td>
                  </tr>
                  <tr className="border-b">
                    <td className="px-4 py-2">
                      <Badge variant="secondary">POST</Badge>
                    </td>
                    <td className="px-4 py-2 font-mono text-xs">
                      /v1/templates/{"{id}"}/execute
                    </td>
                    <td className="px-4 py-2 text-muted-foreground">
                      Execute a template
                    </td>
                  </tr>
                  <tr>
                    <td className="px-4 py-2">
                      <Badge>GET</Badge>
                    </td>
                    <td className="px-4 py-2 font-mono text-xs">/v1/health</td>
                    <td className="px-4 py-2 text-muted-foreground">
                      Health check
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
