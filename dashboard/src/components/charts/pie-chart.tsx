"use client";

import {
  PieChart as RechartsPieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";

interface PieChartProps {
  title?: string;
  data: Array<{ name: string; value: number; color?: string }>;
  height?: number;
  loading?: boolean;
  formatValue?: (value: number) => string;
  showLegend?: boolean;
}

const DEFAULT_COLORS = [
  "hsl(142, 76%, 36%)", // Green (Haiku)
  "hsl(221, 83%, 53%)", // Blue (Sonnet)
  "hsl(271, 91%, 65%)", // Purple (Opus)
  "hsl(25, 95%, 53%)",  // Orange
  "hsl(173, 58%, 39%)", // Teal
  "hsl(43, 96%, 56%)",  // Yellow
];

export function PieChart({
  title,
  data,
  height = 300,
  loading = false,
  formatValue,
  showLegend = true,
}: PieChartProps) {
  if (loading) {
    return <PieChartSkeleton title={title} height={height} />;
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
          <RechartsPieChart>
            <Pie
              data={data}
              cx="50%"
              cy="50%"
              innerRadius={60}
              outerRadius={80}
              paddingAngle={2}
              dataKey="value"
              labelLine={false}
            >
              {data.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={entry.color || DEFAULT_COLORS[index % DEFAULT_COLORS.length]}
                />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                backgroundColor: "hsl(var(--popover))",
                border: "1px solid hsl(var(--border))",
                borderRadius: "8px",
                color: "hsl(var(--popover-foreground))",
              }}
              formatter={(value: number | undefined) => [
                value !== undefined ? (formatValue ? formatValue(value) : value) : 0,
              ]}
            />
            {showLegend && (
              <Legend
                verticalAlign="bottom"
                height={36}
                formatter={(value) => (
                  <span className="text-sm text-muted-foreground">{value}</span>
                )}
              />
            )}
          </RechartsPieChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}

function PieChartSkeleton({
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
        <div className="flex items-center justify-center" style={{ height }}>
          <Skeleton className="h-40 w-40 rounded-full" />
        </div>
      </CardContent>
    </Card>
  );
}
