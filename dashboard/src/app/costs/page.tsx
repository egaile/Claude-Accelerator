"use client";

import { useState } from "react";
import { Header } from "@/components/layout/header";
import { StatsCard } from "@/components/shared/stats-card";
import { AreaChart } from "@/components/charts/area-chart";
import { PieChart } from "@/components/charts/pie-chart";
import { BarChart } from "@/components/charts/bar-chart";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Slider } from "@/components/ui/slider";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import {
  useCostBreakdown,
  useTotalCost,
  useUsageSummary,
} from "@/lib/hooks/use-api";
import { DollarSign, TrendingUp, Calculator, PiggyBank } from "lucide-react";
import { getModelColor } from "@/components/shared/model-badge";

// Model pricing constants
const PRICING = {
  haiku: { input: 0.00025, output: 0.00125 },
  sonnet: { input: 0.003, output: 0.015 },
  opus: { input: 0.015, output: 0.075 },
};

export default function CostsPage() {
  const [days, setDays] = useState(7);
  const [calcRequests, setCalcRequests] = useState(1000);
  const [calcInputTokens, setCalcInputTokens] = useState(500);
  const [calcOutputTokens, setCalcOutputTokens] = useState(200);
  const [haikuPct, setHaikuPct] = useState(60);
  const [sonnetPct, setSonnetPct] = useState(30);

  const opusPct = 100 - haikuPct - sonnetPct;

  const { data: costByModel, isLoading: modelLoading } = useCostBreakdown(
    days,
    "model"
  );
  const { data: costByTask, isLoading: taskLoading } = useCostBreakdown(
    days,
    "task_type"
  );
  const { data: totalCost, isLoading: totalLoading } = useTotalCost(days);
  const { data: usage, isLoading: usageLoading } = useUsageSummary(days);

  // Format functions
  const formatCurrency = (value: number) =>
    new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: 4,
    }).format(value);

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  };

  // Cost chart data
  const costChartData =
    usage?.daily_breakdown?.map((d) => ({
      date: formatDate(d.date),
      cost: d.total_cost,
    })) ?? [];

  // Model breakdown data
  const modelPieData =
    costByModel?.items?.map((item) => ({
      name: item.category.includes("haiku")
        ? "Haiku"
        : item.category.includes("sonnet")
        ? "Sonnet"
        : item.category.includes("opus")
        ? "Opus"
        : item.category,
      value: item.total_cost,
      color: getModelColor(item.category),
    })) ?? [];

  // Task type breakdown data
  const taskBarData =
    costByTask?.items?.map((item) => ({
      name: item.category,
      value: item.total_cost,
    })) ?? [];

  // Calculate estimated costs
  const calculateCost = (
    requests: number,
    inputTokens: number,
    outputTokens: number,
    model: "haiku" | "sonnet" | "opus"
  ) => {
    const pricing = PRICING[model];
    return (
      requests *
      ((inputTokens / 1000) * pricing.input +
        (outputTokens / 1000) * pricing.output)
    );
  };

  const dailyCost =
    calculateCost(
      calcRequests * (haikuPct / 100),
      calcInputTokens,
      calcOutputTokens,
      "haiku"
    ) +
    calculateCost(
      calcRequests * (sonnetPct / 100),
      calcInputTokens,
      calcOutputTokens,
      "sonnet"
    ) +
    calculateCost(
      calcRequests * (opusPct / 100),
      calcInputTokens,
      calcOutputTokens,
      "opus"
    );

  const sonnetOnlyCost = calculateCost(
    calcRequests,
    calcInputTokens,
    calcOutputTokens,
    "sonnet"
  );

  const savings = sonnetOnlyCost - dailyCost;
  const savingsPercent =
    sonnetOnlyCost > 0 ? ((savings / sonnetOnlyCost) * 100).toFixed(0) : 0;

  return (
    <div className="flex flex-col">
      <Header
        title="Cost Analytics"
        description="Track and optimize your API spending"
      />

      <div className="flex-1 space-y-6 p-6">
        {/* Controls */}
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-2">
            <Label htmlFor="period">Time Period</Label>
            <Select
              value={days.toString()}
              onValueChange={(v) => setDays(parseInt(v))}
            >
              <SelectTrigger className="w-[120px]" id="period">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="7">7 days</SelectItem>
                <SelectItem value="14">14 days</SelectItem>
                <SelectItem value="30">30 days</SelectItem>
                <SelectItem value="60">60 days</SelectItem>
                <SelectItem value="90">90 days</SelectItem>
              </SelectContent>
            </Select>
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <StatsCard
            title="Total Cost"
            value={formatCurrency(totalCost?.total_cost ?? 0)}
            description={`Last ${days} days`}
            icon={DollarSign}
            loading={totalLoading}
          />
          <StatsCard
            title="Daily Average"
            value={formatCurrency(totalCost?.daily_average ?? 0)}
            description="Per day"
            icon={TrendingUp}
            loading={totalLoading}
          />
          <StatsCard
            title="Monthly Projection"
            value={formatCurrency(totalCost?.monthly_projection ?? 0)}
            description="Estimated"
            icon={Calculator}
            loading={totalLoading}
          />
          <StatsCard
            title="Requests"
            value={usage?.total_requests?.toLocaleString() ?? "0"}
            description={`Last ${days} days`}
            icon={DollarSign}
            loading={usageLoading}
          />
        </div>

        {/* Charts */}
        <div className="grid gap-6 lg:grid-cols-2">
          <AreaChart
            title="Daily Cost Trend"
            data={costChartData}
            dataKey="cost"
            xAxisKey="date"
            loading={usageLoading}
            color="hsl(142, 76%, 36%)"
            height={280}
            formatValue={(v) => formatCurrency(v)}
          />

          <PieChart
            title="Cost by Model"
            data={modelPieData}
            loading={modelLoading}
            formatValue={(v) => formatCurrency(v)}
            height={280}
          />
        </div>

        <div className="grid gap-6 lg:grid-cols-1">
          <BarChart
            title="Cost by Task Type"
            data={taskBarData}
            loading={taskLoading}
            formatValue={(v) => formatCurrency(v)}
            height={300}
          />
        </div>

        {/* Cost Calculator */}
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <Calculator className="h-5 w-5 text-primary" />
              <CardTitle className="text-base font-medium">
                Cost Calculator
              </CardTitle>
            </div>
            <CardDescription>
              Estimate your costs based on usage patterns
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="grid gap-6 lg:grid-cols-2">
              {/* Inputs */}
              <div className="space-y-6">
                <div className="space-y-2">
                  <Label>Daily Requests: {calcRequests.toLocaleString()}</Label>
                  <Slider
                    value={[calcRequests]}
                    onValueChange={([v]) => setCalcRequests(v)}
                    min={100}
                    max={100000}
                    step={100}
                  />
                </div>

                <div className="space-y-2">
                  <Label>
                    Avg Input Tokens: {calcInputTokens.toLocaleString()}
                  </Label>
                  <Slider
                    value={[calcInputTokens]}
                    onValueChange={([v]) => setCalcInputTokens(v)}
                    min={50}
                    max={5000}
                    step={50}
                  />
                </div>

                <div className="space-y-2">
                  <Label>
                    Avg Output Tokens: {calcOutputTokens.toLocaleString()}
                  </Label>
                  <Slider
                    value={[calcOutputTokens]}
                    onValueChange={([v]) => setCalcOutputTokens(v)}
                    min={50}
                    max={2000}
                    step={50}
                  />
                </div>

                <Separator />

                <div className="space-y-2">
                  <Label className="flex items-center justify-between">
                    <span>Haiku %</span>
                    <Badge variant="secondary">{haikuPct}%</Badge>
                  </Label>
                  <Slider
                    value={[haikuPct]}
                    onValueChange={([v]) => {
                      setHaikuPct(v);
                      if (v + sonnetPct > 100) {
                        setSonnetPct(100 - v);
                      }
                    }}
                    min={0}
                    max={100}
                    step={5}
                  />
                </div>

                <div className="space-y-2">
                  <Label className="flex items-center justify-between">
                    <span>Sonnet %</span>
                    <Badge variant="secondary">{sonnetPct}%</Badge>
                  </Label>
                  <Slider
                    value={[sonnetPct]}
                    onValueChange={([v]) => {
                      setSonnetPct(Math.min(v, 100 - haikuPct));
                    }}
                    min={0}
                    max={100 - haikuPct}
                    step={5}
                  />
                </div>

                <div className="space-y-2">
                  <Label className="flex items-center justify-between">
                    <span>Opus %</span>
                    <Badge variant="secondary">{opusPct}%</Badge>
                  </Label>
                  <div className="h-2 rounded-full bg-muted">
                    <div
                      className="h-2 rounded-full bg-purple-500"
                      style={{ width: `${opusPct}%` }}
                    />
                  </div>
                </div>
              </div>

              {/* Results */}
              <div className="space-y-4">
                <div className="rounded-lg border bg-muted/50 p-6 space-y-4">
                  <h4 className="font-medium">Estimated Costs</h4>

                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <p className="text-sm text-muted-foreground">Daily</p>
                      <p className="text-2xl font-bold">
                        {formatCurrency(dailyCost)}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm text-muted-foreground">Weekly</p>
                      <p className="text-2xl font-bold">
                        {formatCurrency(dailyCost * 7)}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm text-muted-foreground">Monthly</p>
                      <p className="text-2xl font-bold">
                        {formatCurrency(dailyCost * 30)}
                      </p>
                    </div>
                    <div>
                      <p className="text-sm text-muted-foreground">Yearly</p>
                      <p className="text-2xl font-bold">
                        {formatCurrency(dailyCost * 365)}
                      </p>
                    </div>
                  </div>
                </div>

                {savings > 0 && (
                  <div className="rounded-lg border border-green-200 bg-green-50 p-6 dark:border-green-900 dark:bg-green-900/20">
                    <div className="flex items-center gap-2">
                      <PiggyBank className="h-5 w-5 text-green-600 dark:text-green-400" />
                      <h4 className="font-medium text-green-700 dark:text-green-300">
                        Routing Savings
                      </h4>
                    </div>
                    <p className="mt-2 text-sm text-green-600 dark:text-green-400">
                      Compared to using Sonnet for all requests:
                    </p>
                    <p className="mt-1 text-2xl font-bold text-green-700 dark:text-green-300">
                      {formatCurrency(savings * 30)}/month ({savingsPercent}%
                      savings)
                    </p>
                  </div>
                )}
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Pricing Reference */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-medium">
              Model Pricing Reference
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="rounded-lg border">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b bg-muted/50">
                    <th className="px-4 py-2 text-left font-medium">Model</th>
                    <th className="px-4 py-2 text-right font-medium">
                      Input (per 1K tokens)
                    </th>
                    <th className="px-4 py-2 text-right font-medium">
                      Output (per 1K tokens)
                    </th>
                    <th className="px-4 py-2 text-right font-medium">
                      ~Latency
                    </th>
                    <th className="px-4 py-2 text-left font-medium">
                      Best For
                    </th>
                  </tr>
                </thead>
                <tbody>
                  <tr className="border-b">
                    <td className="px-4 py-2">
                      <Badge className="bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400">
                        Haiku
                      </Badge>
                    </td>
                    <td className="px-4 py-2 text-right font-mono">$0.00025</td>
                    <td className="px-4 py-2 text-right font-mono">$0.00125</td>
                    <td className="px-4 py-2 text-right">~300ms</td>
                    <td className="px-4 py-2 text-muted-foreground">
                      Simple tasks, classification
                    </td>
                  </tr>
                  <tr className="border-b">
                    <td className="px-4 py-2">
                      <Badge className="bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-400">
                        Sonnet
                      </Badge>
                    </td>
                    <td className="px-4 py-2 text-right font-mono">$0.003</td>
                    <td className="px-4 py-2 text-right font-mono">$0.015</td>
                    <td className="px-4 py-2 text-right">~800ms</td>
                    <td className="px-4 py-2 text-muted-foreground">
                      Balanced tasks, coding
                    </td>
                  </tr>
                  <tr>
                    <td className="px-4 py-2">
                      <Badge className="bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-400">
                        Opus
                      </Badge>
                    </td>
                    <td className="px-4 py-2 text-right font-mono">$0.015</td>
                    <td className="px-4 py-2 text-right font-mono">$0.075</td>
                    <td className="px-4 py-2 text-right">~1500ms</td>
                    <td className="px-4 py-2 text-muted-foreground">
                      Complex reasoning, analysis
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
