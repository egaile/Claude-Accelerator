"use client";

import { useTheme } from "next-themes";
import { Moon, Sun, RefreshCw, CheckCircle2, XCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { useHealth } from "@/lib/hooks/use-api";
import { useQueryClient } from "@tanstack/react-query";
import { cn } from "@/lib/utils";

interface HeaderProps {
  title: string;
  description?: string;
}

export function Header({ title, description }: HeaderProps) {
  const { setTheme, theme } = useTheme();
  const { data: health, isLoading: healthLoading } = useHealth();
  const queryClient = useQueryClient();

  const isHealthy = health?.status === "healthy";

  const handleRefresh = () => {
    queryClient.invalidateQueries();
  };

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center justify-between border-b bg-background/95 px-6 backdrop-blur supports-[backdrop-filter]:bg-background/60">
      <div>
        <h1 className="text-xl font-semibold">{title}</h1>
        {description && (
          <p className="text-sm text-muted-foreground">{description}</p>
        )}
      </div>

      <div className="flex items-center gap-2">
        {/* Health Status */}
        <div
          className={cn(
            "flex items-center gap-2 rounded-full px-3 py-1 text-xs font-medium",
            healthLoading && "bg-muted text-muted-foreground",
            !healthLoading && isHealthy && "bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400",
            !healthLoading && !isHealthy && "bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400"
          )}
        >
          {healthLoading ? (
            <>
              <RefreshCw className="h-3 w-3 animate-spin" />
              <span>Checking...</span>
            </>
          ) : isHealthy ? (
            <>
              <CheckCircle2 className="h-3 w-3" />
              <span>API Connected</span>
            </>
          ) : (
            <>
              <XCircle className="h-3 w-3" />
              <span>API Offline</span>
            </>
          )}
        </div>

        {/* Refresh Button */}
        <Button variant="ghost" size="icon" onClick={handleRefresh}>
          <RefreshCw className="h-4 w-4" />
          <span className="sr-only">Refresh</span>
        </Button>

        {/* Theme Toggle */}
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="ghost" size="icon">
              <Sun className="h-4 w-4 rotate-0 scale-100 transition-all dark:-rotate-90 dark:scale-0" />
              <Moon className="absolute h-4 w-4 rotate-90 scale-0 transition-all dark:rotate-0 dark:scale-100" />
              <span className="sr-only">Toggle theme</span>
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem onClick={() => setTheme("light")}>
              Light
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => setTheme("dark")}>
              Dark
            </DropdownMenuItem>
            <DropdownMenuItem onClick={() => setTheme("system")}>
              System
            </DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
    </header>
  );
}
