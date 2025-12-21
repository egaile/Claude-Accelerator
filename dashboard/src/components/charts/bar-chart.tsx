"use client";

import {
  BarChart as RechartsBarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

interface BarChartProps {
  title?: string;
  data: Array<{ name: string; value: number; color?: string }>;
  height?: number;
  loading?: boolean;
  formatValue?: (value: number) => string;
  horizontal?: boolean;
}

const DEFAULT_COLORS = [
  "hsl(var(--primary))",
  "hsl(221, 83%, 53%)",
  "hsl(142, 76%, 36%)",
  "hsl(271, 91%, 65%)",
  "hsl(25, 95%, 53%)",
  "hsl(173, 58%, 39%)",
];

export function BarChart({
  title,
  data,
  height = 300,
  loading = false,
  formatValue,
  horizontal = false,
}: BarChartProps) {
  if (loading) {
    return <BarChartSkeleton title={title} height={height} />;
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
          <RechartsBarChart
            data={data}
            layout={horizontal ? "vertical" : "horizontal"}
          >
            <CartesianGrid strokeDasharray="3 3" className="stroke-muted" />
            {horizontal ? (
              <>
                <XAxis
                  type="number"
                  tickFormatter={formatValue}
                  tick={{ fill: "currentColor", fontSize: 12 }}
                  tickLine={{ stroke: "currentColor", opacity: 0.3 }}
                  axisLine={{ stroke: "currentColor", opacity: 0.3 }}
                  className="text-muted-foreground"
                />
                <YAxis
                  type="category"
                  dataKey="name"
                  tick={{ fill: "currentColor", fontSize: 12 }}
                  tickLine={{ stroke: "currentColor", opacity: 0.3 }}
                  axisLine={{ stroke: "currentColor", opacity: 0.3 }}
                  width={80}
                  className="text-muted-foreground"
                />
              </>
            ) : (
              <>
                <XAxis
                  dataKey="name"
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
              </>
            )}
            <Tooltip
              contentStyle={{
                backgroundColor: "hsl(var(--popover))",
                border: "1px solid hsl(var(--border))",
                borderRadius: "8px",
                color: "hsl(var(--popover-foreground))",
              }}
              formatter={(value: number | undefined | null) => {
                if (value === undefined || value === null || Number.isNaN(value)) {
                  return ['N/A'];
                }
                return [formatValue ? formatValue(value) : value];
              }}
            />
            <Bar dataKey="value" radius={[4, 4, 0, 0]}>
              {data.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={entry.color || DEFAULT_COLORS[index % DEFAULT_COLORS.length]}
                />
              ))}
            </Bar>
          </RechartsBarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}

function BarChartSkeleton({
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
