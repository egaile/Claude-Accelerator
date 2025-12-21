"use client";

import { useState } from "react";
import { Header } from "@/components/layout/header";
import { StatsCard } from "@/components/shared/stats-card";
import { AreaChart } from "@/components/charts/area-chart";
import { PieChart } from "@/components/charts/pie-chart";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";
import { Badge } from "@/components/ui/badge";
import {
  useUsageSummary,
  useModelDistribution,
  useTotalCost,
} from "@/lib/hooks/use-api";
import { Activity, DollarSign, Timer, Zap, RefreshCw } from "lucide-react";
import { getModelColor } from "@/components/shared/model-badge";
import { useQueryClient } from "@tanstack/react-query";

export default function AnalyticsPage() {
  const [days, setDays] = useState(7);
  const [autoRefresh, setAutoRefresh] = useState(false);
  const queryClient = useQueryClient();

  const { data: usage, isLoading: usageLoading } = useUsageSummary(days);
  const { data: distribution, isLoading: distributionLoading } =
    useModelDistribution(days);
  const { data: totalCost, isLoading: costLoading } = useTotalCost(days);

  // Format functions
  const formatCurrency = (value: number) =>
    new Intl.NumberFormat("en-US", {
      style: "currency",
      currency: "USD",
      minimumFractionDigits: 2,
    }).format(value);

  const formatNumber = (value: number) =>
    new Intl.NumberFormat("en-US").format(value);

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
  };

  // Calculate stats
  const totalRequests = usage?.total_requests ?? 0;
  const cost = usage?.total_cost ?? 0;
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

  // Prepare chart data
  const usageChartData =
    usage?.daily_breakdown?.map((d) => ({
      date: formatDate(d.date),
      requests: d.request_count,
      cost: d.total_cost,
      tokens: d.total_input_tokens + d.total_output_tokens,
    })) ?? [];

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
        title="Usage Analytics"
        description="Real-time metrics and usage patterns"
      />

      <div className="flex-1 space-y-6 p-6">
        {/* Controls */}
        <div className="flex items-center justify-between">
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

          <div className="flex items-center gap-4">
            <div className="flex items-center gap-2">
              <Switch
                id="auto-refresh"
                checked={autoRefresh}
                onCheckedChange={setAutoRefresh}
              />
              <Label htmlFor="auto-refresh" className="flex items-center gap-1">
                <RefreshCw className="h-3 w-3" />
                Auto-refresh
              </Label>
            </div>
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
          <StatsCard
            title="Total Requests"
            value={formatNumber(totalRequests)}
            description={`Last ${days} days`}
            icon={Activity}
            loading={usageLoading}
          />
          <StatsCard
            title="Total Cost"
            value={formatCurrency(cost)}
            description={`Last ${days} days`}
            icon={DollarSign}
            loading={usageLoading}
          />
          <StatsCard
            title="Avg Latency"
            value={`${avgLatency}ms`}
            description={`Last ${days} days`}
            icon={Timer}
            loading={usageLoading}
          />
          <StatsCard
            title="Total Tokens"
            value={formatNumber(totalTokens)}
            description={`Last ${days} days`}
            icon={Zap}
            loading={usageLoading}
          />
        </div>

        {/* Charts */}
        <div className="grid gap-6 lg:grid-cols-2">
          <AreaChart
            title="Daily Requests"
            data={usageChartData}
            dataKey="requests"
            xAxisKey="date"
            loading={usageLoading}
            color="hsl(221, 83%, 53%)"
            height={280}
          />

          <PieChart
            title="Model Distribution"
            data={pieData}
            loading={distributionLoading}
            formatValue={(v) => `${v} requests`}
            height={280}
          />
        </div>

        <div className="grid gap-6 lg:grid-cols-2">
          <AreaChart
            title="Daily Cost"
            data={usageChartData}
            dataKey="cost"
            xAxisKey="date"
            loading={usageLoading}
            color="hsl(142, 76%, 36%)"
            height={280}
            formatValue={(v) => formatCurrency(v)}
          />

          <AreaChart
            title="Daily Tokens"
            data={usageChartData}
            dataKey="tokens"
            xAxisKey="date"
            loading={usageLoading}
            color="hsl(271, 91%, 65%)"
            height={280}
            formatValue={(v) => formatNumber(v)}
          />
        </div>

        {/* Daily Breakdown Table */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base font-medium">
              Daily Breakdown
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="rounded-lg border">
              <table className="w-full text-sm">
                <thead>
                  <tr className="border-b bg-muted/50">
                    <th className="px-4 py-2 text-left font-medium">Date</th>
                    <th className="px-4 py-2 text-right font-medium">
                      Requests
                    </th>
                    <th className="px-4 py-2 text-right font-medium">
                      Input Tokens
                    </th>
                    <th className="px-4 py-2 text-right font-medium">
                      Output Tokens
                    </th>
                    <th className="px-4 py-2 text-right font-medium">Cost</th>
                    <th className="px-4 py-2 text-right font-medium">
                      Avg Latency
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {usageLoading ? (
                    <tr>
                      <td colSpan={6} className="px-4 py-8 text-center">
                        Loading...
                      </td>
                    </tr>
                  ) : usage?.daily_breakdown?.length === 0 ? (
                    <tr>
                      <td
                        colSpan={6}
                        className="px-4 py-8 text-center text-muted-foreground"
                      >
                        No data available
                      </td>
                    </tr>
                  ) : (
                    usage?.daily_breakdown?.map((day) => (
                      <tr key={day.date} className="border-b last:border-0">
                        <td className="px-4 py-2">{formatDate(day.date)}</td>
                        <td className="px-4 py-2 text-right">
                          {formatNumber(day.request_count)}
                        </td>
                        <td className="px-4 py-2 text-right">
                          {formatNumber(day.total_input_tokens)}
                        </td>
                        <td className="px-4 py-2 text-right">
                          {formatNumber(day.total_output_tokens)}
                        </td>
                        <td className="px-4 py-2 text-right">
                          {formatCurrency(day.total_cost)}
                        </td>
                        <td className="px-4 py-2 text-right">
                          <Badge variant="secondary">
                            {Math.round(day.avg_latency_ms)}ms
                          </Badge>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
