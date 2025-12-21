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
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Switch } from "@/components/ui/switch";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Separator } from "@/components/ui/separator";
import { Badge } from "@/components/ui/badge";
import { useAppStore } from "@/lib/stores/app-store";
import { useHealth } from "@/lib/hooks/use-api";
import { API_BASE_URL } from "@/lib/api/client";
import {
  Settings,
  Server,
  RefreshCw,
  Palette,
  Timer,
  Trash2,
  CheckCircle2,
  XCircle,
} from "lucide-react";
import { toast } from "sonner";
import { useTheme } from "next-themes";
import { useQueryClient } from "@tanstack/react-query";

export default function SettingsPage() {
  const { theme, setTheme } = useTheme();
  const queryClient = useQueryClient();
  const { data: health, isLoading: healthLoading, refetch } = useHealth();

  const {
    defaultDays,
    autoRefreshInterval,
    setDefaultDays,
    setAutoRefreshInterval,
  } = useAppStore();

  const handleClearCache = () => {
    queryClient.clear();
    toast.success("Cache cleared successfully");
  };

  const handleTestConnection = async () => {
    await refetch();
    if (health?.status === "healthy") {
      toast.success("API connection successful");
    } else {
      toast.error("API connection failed");
    }
  };

  return (
    <div className="flex flex-col">
      <Header
        title="Settings"
        description="Configure your dashboard preferences"
      />

      <div className="flex-1 p-6 max-w-2xl space-y-6">
        {/* API Configuration */}
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <Server className="h-5 w-5 text-primary" />
              <CardTitle className="text-base">API Configuration</CardTitle>
            </div>
            <CardDescription>
              Backend API connection settings
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <Label htmlFor="api-url">API URL</Label>
              <div className="flex gap-2">
                <Input
                  id="api-url"
                  value={API_BASE_URL}
                  readOnly
                  className="font-mono text-sm"
                />
                <Button variant="outline" onClick={handleTestConnection}>
                  <RefreshCw className="h-4 w-4 mr-2" />
                  Test
                </Button>
              </div>
              <p className="text-xs text-muted-foreground">
                Set via NEXT_PUBLIC_API_URL environment variable
              </p>
            </div>

            <Separator />

            <div className="space-y-2">
              <Label>Connection Status</Label>
              <div className="flex items-center gap-2">
                {healthLoading ? (
                  <Badge variant="secondary">
                    <RefreshCw className="h-3 w-3 animate-spin mr-1" />
                    Checking...
                  </Badge>
                ) : health?.status === "healthy" ? (
                  <Badge className="bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400">
                    <CheckCircle2 className="h-3 w-3 mr-1" />
                    Connected
                  </Badge>
                ) : (
                  <Badge variant="destructive">
                    <XCircle className="h-3 w-3 mr-1" />
                    Disconnected
                  </Badge>
                )}
              </div>
              {health && (
                <div className="text-xs text-muted-foreground space-y-1 mt-2">
                  <p>Version: {health.version}</p>
                  <p>Environment: {health.environment}</p>
                </div>
              )}
            </div>
          </CardContent>
        </Card>

        {/* Appearance */}
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <Palette className="h-5 w-5 text-primary" />
              <CardTitle className="text-base">Appearance</CardTitle>
            </div>
            <CardDescription>
              Customize the look and feel
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <Label htmlFor="theme">Theme</Label>
                <p className="text-xs text-muted-foreground">
                  Choose your preferred color scheme
                </p>
              </div>
              <Select value={theme} onValueChange={setTheme}>
                <SelectTrigger className="w-[120px]" id="theme">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="light">Light</SelectItem>
                  <SelectItem value="dark">Dark</SelectItem>
                  <SelectItem value="system">System</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </CardContent>
        </Card>

        {/* Data & Refresh */}
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <Timer className="h-5 w-5 text-primary" />
              <CardTitle className="text-base">Data & Refresh</CardTitle>
            </div>
            <CardDescription>
              Configure data loading preferences
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <Label htmlFor="default-days">Default Time Period</Label>
                <p className="text-xs text-muted-foreground">
                  Default date range for analytics
                </p>
              </div>
              <Select
                value={defaultDays.toString()}
                onValueChange={(v) => setDefaultDays(parseInt(v))}
              >
                <SelectTrigger className="w-[120px]" id="default-days">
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

            <Separator />

            <div className="flex items-center justify-between">
              <div>
                <Label htmlFor="refresh-interval">Auto-Refresh Interval</Label>
                <p className="text-xs text-muted-foreground">
                  How often to refresh data automatically
                </p>
              </div>
              <Select
                value={autoRefreshInterval.toString()}
                onValueChange={(v) => setAutoRefreshInterval(parseInt(v))}
              >
                <SelectTrigger className="w-[120px]" id="refresh-interval">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="30000">30 seconds</SelectItem>
                  <SelectItem value="60000">1 minute</SelectItem>
                  <SelectItem value="300000">5 minutes</SelectItem>
                  <SelectItem value="0">Disabled</SelectItem>
                </SelectContent>
              </Select>
            </div>
          </CardContent>
        </Card>

        {/* Cache */}
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <Trash2 className="h-5 w-5 text-primary" />
              <CardTitle className="text-base">Cache</CardTitle>
            </div>
            <CardDescription>
              Manage cached data
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Button variant="outline" onClick={handleClearCache}>
              <Trash2 className="h-4 w-4 mr-2" />
              Clear All Cached Data
            </Button>
            <p className="text-xs text-muted-foreground mt-2">
              This will clear all cached API responses and force a fresh reload
            </p>
          </CardContent>
        </Card>

        {/* About */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">About</CardTitle>
          </CardHeader>
          <CardContent className="space-y-2 text-sm text-muted-foreground">
            <p>
              <strong>Claude Partner Accelerator Dashboard</strong>
            </p>
            <p>
              An open-source toolkit for intelligent model routing, prompt
              templates, and cost analytics for Claude AI.
            </p>
            <p className="pt-2">
              <a
                href="https://github.com/egaile/Claude-Accelerator"
                target="_blank"
                rel="noopener noreferrer"
                className="text-primary hover:underline"
              >
                View on GitHub
              </a>
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
