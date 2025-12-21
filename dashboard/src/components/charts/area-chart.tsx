"use client";

import {
  AreaChart as RechartsAreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

interface AreaChartProps {
  title?: string;
  data: Array<Record<string, unknown>>;
  dataKey: string;
  xAxisKey?: string;
  color?: string;
  height?: number;
  loading?: boolean;
  formatValue?: (value: number) => string;
  formatXAxis?: (value: string) => string;
}

export function AreaChart({
  title,
  data,
  dataKey,
  xAxisKey = "date",
  color = "hsl(var(--primary))",
  height = 300,
  loading = false,
  formatValue,
  formatXAxis,
}: AreaChartProps) {
  if (loading) {
    return <AreaChartSkeleton title={title} height={height} />;
  }

  return (
    <Card>
      {title && (
        <CardHeader>
          <CardTitle className="text-base font-medium">{title}</CardTitle>
        </CardHeader>
      )}
      <CardContent className={title ? "" : "pt-6"}>
        <ResponsiveContainer width="100%" height={height}>
          <RechartsAreaChart data={data}>
            <defs>
              <linearGradient id={`gradient-${dataKey}`} x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor={color} stopOpacity={0.3} />
                <stop offset="95%" stopColor={color} stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
            <XAxis
              dataKey={xAxisKey}
              tickFormatter={formatXAxis}
              tick={{ fill: "currentColor", fontSize: 12 }}
              tickLine={{ stroke: "currentColor", opacity: 0.3 }}
              axisLine={{ stroke: "currentColor", opacity: 0.3 }}
              className="text-muted-foreground"
            />
            <YAxis
              tickFormatter={formatValue}
              tick={{ fill: "currentColor", fontSize: 12 }}
              tickLine={{ stroke: "currentColor", opacity: 0.3 }}
              axisLine={{ stroke: "currentColor", opacity: 0.3 }}
              className="text-muted-foreground"
            />
            <Tooltip
              contentStyle={{
                backgroundColor: "hsl(var(--popover))",
                border: "1px solid hsl(var(--border))",
                borderRadius: "8px",
                color: "hsl(var(--popover-foreground))",
              }}
              formatter={(value: number | undefined | null) => {
                if (value === undefined || value === null || Number.isNaN(value)) {
                  return ['N/A', dataKey];
                }
                return [formatValue ? formatValue(value) : value, dataKey];
              }}
            />
            <Area
              type="monotone"
              dataKey={dataKey}
              stroke={color}
              strokeWidth={2}
              fill={`url(#gradient-${dataKey})`}
              dot={{ fill: color, strokeWidth: 2, r: 4 }}
              activeDot={{ r: 6, fill: color }}
            />
          </RechartsAreaChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}

function AreaChartSkeleton({
  title,
  height = 300,
}: {
  title?: string;
  height?: number;
}) {
  return (
    <Card>
      {title && (
        <CardHeader>
          <Skeleton className="h-5 w-40" />
        </CardHeader>
      )}
      <CardContent className={title ? "" : "pt-6"}>
        <Skeleton className="w-full" style={{ height }} />
      </CardContent>
    </Card>
  );
}
