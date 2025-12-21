"use client";

import { useState, useEffect } from "react";
import Link from "next/link";
import { Header } from "@/components/layout/header";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import { SimpleCode } from "@/components/shared/code-snippet";
import {
  CheckCircle2,
  Circle,
  ArrowRight,
  ExternalLink,
  Zap,
  FileCode2,
  GitCompare,
  BarChart3,
} from "lucide-react";

interface Step {
  id: string;
  title: string;
  description: string;
  completed: boolean;
}

const STORAGE_KEY = "cpa-onboarding-progress";

const initialSteps: Step[] = [
  {
    id: "api-configured",
    title: "API Connection",
    description: "Verify the backend API is connected",
    completed: false,
  },
  {
    id: "first-route",
    title: "Test Model Routing",
    description: "Try the intelligent model router",
    completed: false,
  },
  {
    id: "first-template",
    title: "Execute a Template",
    description: "Run your first prompt template",
    completed: false,
  },
  {
    id: "view-analytics",
    title: "View Analytics",
    description: "Check usage and cost metrics",
    completed: false,
  },
];

export default function GettingStartedPage() {
  const [steps, setSteps] = useState<Step[]>(initialSteps);

  // Load progress from localStorage
  useEffect(() => {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) {
      try {
        const completed = JSON.parse(saved) as string[];
        setSteps((prev) =>
          prev.map((step) => ({
            ...step,
            completed: completed.includes(step.id),
          }))
        );
      } catch {
        // Ignore invalid data
      }
    }
  }, []);

  const toggleStep = (id: string) => {
    setSteps((prev) => {
      const updated = prev.map((step) =>
        step.id === id ? { ...step, completed: !step.completed } : step
      );
      // Save to localStorage
      const completed = updated.filter((s) => s.completed).map((s) => s.id);
      localStorage.setItem(STORAGE_KEY, JSON.stringify(completed));
      return updated;
    });
  };

  const completedCount = steps.filter((s) => s.completed).length;
  const progress = (completedCount / steps.length) * 100;

  return (
    <div className="flex flex-col">
      <Header
        title="Getting Started"
        description="Learn how to set up and use the Claude Partner Accelerator"
      />

      <div className="flex-1 p-6 space-y-8 max-w-4xl">
        {/* Progress Card */}
        <Card>
          <CardHeader>
            <div className="flex items-center justify-between">
              <CardTitle className="text-base">Your Progress</CardTitle>
              <Badge variant={completedCount === steps.length ? "default" : "outline"}>
                {completedCount}/{steps.length} completed
              </Badge>
            </div>
          </CardHeader>
          <CardContent>
            <div className="w-full bg-muted rounded-full h-2">
              <div
                className="bg-primary h-2 rounded-full transition-all"
                style={{ width: `${progress}%` }}
              />
            </div>
            <div className="mt-4 space-y-3">
              {steps.map((step) => (
                <button
                  key={step.id}
                  onClick={() => toggleStep(step.id)}
                  className="flex items-center gap-3 w-full text-left hover:bg-muted/50 p-2 rounded-lg transition-colors"
                >
                  {step.completed ? (
                    <CheckCircle2 className="h-5 w-5 text-green-500" />
                  ) : (
                    <Circle className="h-5 w-5 text-muted-foreground" />
                  )}
                  <div>
                    <p className={`text-sm font-medium ${step.completed ? "line-through text-muted-foreground" : ""}`}>
                      {step.title}
                    </p>
                    <p className="text-xs text-muted-foreground">
                      {step.description}
                    </p>
                  </div>
                </button>
              ))}
            </div>
          </CardContent>
        </Card>

        {/* Step 1: API Configuration */}
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-foreground text-sm font-semibold">
                1
              </div>
              <CardTitle className="text-base">Verify API Connection</CardTitle>
            </div>
            <CardDescription>
              Make sure the backend API is running and connected
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-muted-foreground">
              Check the API status in the header. You should see "API Connected" in green.
              If not, make sure the FastAPI backend is running:
            </p>
            <SimpleCode
              code={`# Start the backend server
cd /path/to/CPA
python3 -m uvicorn src.main:app --reload --port 8080`}
              language="bash"
              title="Start Backend"
            />
            <p className="text-sm text-muted-foreground">
              The dashboard connects to <code className="bg-muted px-1 rounded">http://localhost:8080</code> by default.
              You can change this by setting the <code className="bg-muted px-1 rounded">NEXT_PUBLIC_API_URL</code> environment variable.
            </p>
            <Link href="/settings">
              <Button variant="outline" size="sm">
                Check Settings
                <ArrowRight className="h-4 w-4 ml-2" />
              </Button>
            </Link>
          </CardContent>
        </Card>

        {/* Step 2: Model Routing */}
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-foreground text-sm font-semibold">
                2
              </div>
              <CardTitle className="text-base">Test Model Routing</CardTitle>
            </div>
            <CardDescription>
              See how the intelligent router selects the optimal model
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-muted-foreground">
              The model router analyzes your prompt and automatically selects the best Claude model:
            </p>
            <div className="grid gap-3 md:grid-cols-3">
              <div className="p-3 rounded-lg border">
                <div className="flex items-center gap-2">
                  <Badge className="bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400">Haiku</Badge>
                </div>
                <p className="text-xs text-muted-foreground mt-2">
                  Simple tasks: classification, extraction, quick Q&A
                </p>
              </div>
              <div className="p-3 rounded-lg border">
                <div className="flex items-center gap-2">
                  <Badge className="bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-400">Sonnet</Badge>
                </div>
                <p className="text-xs text-muted-foreground mt-2">
                  Moderate tasks: coding, analysis, content generation
                </p>
              </div>
              <div className="p-3 rounded-lg border">
                <div className="flex items-center gap-2">
                  <Badge className="bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-400">Opus</Badge>
                </div>
                <p className="text-xs text-muted-foreground mt-2">
                  Complex tasks: multi-step reasoning, nuanced analysis
                </p>
              </div>
            </div>
            <Link href="/compare">
              <Button size="sm">
                <GitCompare className="h-4 w-4 mr-2" />
                Try Model Comparison
              </Button>
            </Link>
          </CardContent>
        </Card>

        {/* Step 3: Templates */}
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-foreground text-sm font-semibold">
                3
              </div>
              <CardTitle className="text-base">Execute a Template</CardTitle>
            </div>
            <CardDescription>
              Use pre-built prompt templates for common use cases
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-muted-foreground">
              Templates are production-tested prompts for common tasks. Each template includes:
            </p>
            <ul className="text-sm text-muted-foreground space-y-2">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-green-500" />
                Optimized system and user prompts
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-green-500" />
                Configurable parameters
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-green-500" />
                Recommended model selection
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-green-500" />
                Integration code snippets
              </li>
            </ul>
            <Link href="/templates">
              <Button size="sm">
                <FileCode2 className="h-4 w-4 mr-2" />
                Browse Templates
              </Button>
            </Link>
          </CardContent>
        </Card>

        {/* Step 4: Analytics */}
        <Card>
          <CardHeader>
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-primary-foreground text-sm font-semibold">
                4
              </div>
              <CardTitle className="text-base">Monitor Usage & Costs</CardTitle>
            </div>
            <CardDescription>
              Track your API usage and optimize costs
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-4">
            <p className="text-sm text-muted-foreground">
              The dashboard tracks all API requests and provides insights:
            </p>
            <ul className="text-sm text-muted-foreground space-y-2">
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-green-500" />
                Real-time usage metrics
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-green-500" />
                Cost breakdown by model, task type, template
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-green-500" />
                Monthly cost projections
              </li>
              <li className="flex items-center gap-2">
                <CheckCircle2 className="h-4 w-4 text-green-500" />
                Routing savings calculator
              </li>
            </ul>
            <Link href="/analytics">
              <Button size="sm">
                <BarChart3 className="h-4 w-4 mr-2" />
                View Analytics
              </Button>
            </Link>
          </CardContent>
        </Card>

        {/* Next Steps */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Next Steps</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="grid gap-4 md:grid-cols-2">
              <Link href="/docs/use-cases">
                <div className="p-4 rounded-lg border hover:bg-muted/50 transition-colors cursor-pointer">
                  <p className="font-medium text-sm">Explore Use Cases</p>
                  <p className="text-xs text-muted-foreground mt-1">
                    See real-world examples for your industry
                  </p>
                </div>
              </Link>
              <Link href="/docs/api-reference">
                <div className="p-4 rounded-lg border hover:bg-muted/50 transition-colors cursor-pointer">
                  <p className="font-medium text-sm">API Reference</p>
                  <p className="text-xs text-muted-foreground mt-1">
                    Integrate CPA into your applications
                  </p>
                </div>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
