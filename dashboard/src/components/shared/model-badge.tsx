"use client";

import { Badge } from "@/components/ui/badge";
import { cn } from "@/lib/utils";

interface ModelBadgeProps {
  model: string;
  className?: string;
}

export function ModelBadge({ model, className }: ModelBadgeProps) {
  const modelLower = model.toLowerCase();

  let variant: "default" | "secondary" | "destructive" | "outline" = "secondary";
  let colorClass = "";

  if (modelLower.includes("haiku")) {
    colorClass = "bg-green-100 text-green-800 hover:bg-green-100 dark:bg-green-900/30 dark:text-green-400";
  } else if (modelLower.includes("sonnet")) {
    colorClass = "bg-blue-100 text-blue-800 hover:bg-blue-100 dark:bg-blue-900/30 dark:text-blue-400";
  } else if (modelLower.includes("opus")) {
    colorClass = "bg-purple-100 text-purple-800 hover:bg-purple-100 dark:bg-purple-900/30 dark:text-purple-400";
  }

  // Extract just the model name for display
  const displayName = modelLower.includes("haiku")
    ? "Haiku"
    : modelLower.includes("sonnet")
    ? "Sonnet"
    : modelLower.includes("opus")
    ? "Opus"
    : model;

  return (
    <Badge variant={variant} className={cn(colorClass, className)}>
      {displayName}
    </Badge>
  );
}

export function getModelColor(model: string): string {
  const modelLower = model.toLowerCase();

  if (modelLower.includes("haiku")) {
    return "hsl(142, 76%, 36%)"; // Green
  } else if (modelLower.includes("sonnet")) {
    return "hsl(221, 83%, 53%)"; // Blue
  } else if (modelLower.includes("opus")) {
    return "hsl(271, 91%, 65%)"; // Purple
  }
  return "hsl(var(--primary))";
}
