"use client";

import Link from "next/link";
import { Header } from "@/components/layout/header";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import {
  Rocket,
  Briefcase,
  Code2,
  ArrowRight,
  CheckCircle2,
  Zap,
  DollarSign,
  FileCode2,
} from "lucide-react";

const docSections = [
  {
    title: "Getting Started",
    description: "Learn how to set up and use the Claude Partner Accelerator",
    href: "/docs/getting-started",
    icon: Rocket,
    badge: "Start here",
    badgeVariant: "default" as const,
  },
  {
    title: "Use Cases",
    description: "Explore real-world examples across different industries",
    href: "/docs/use-cases",
    icon: Briefcase,
    badge: "Examples",
    badgeVariant: "outline" as const,
  },
  {
    title: "API Reference",
    description: "Complete API documentation with request/response examples",
    href: "/docs/api-reference",
    icon: Code2,
    badge: "Reference",
    badgeVariant: "outline" as const,
  },
];

const quickLinks = [
  {
    title: "Test Model Routing",
    description: "See how the router selects optimal models",
    href: "/compare",
    icon: Zap,
  },
  {
    title: "Explore Templates",
    description: "Try pre-built prompt templates",
    href: "/templates",
    icon: FileCode2,
  },
  {
    title: "View Cost Analytics",
    description: "Track usage and optimize spend",
    href: "/costs",
    icon: DollarSign,
  },
];

const features = [
  {
    title: "Intelligent Model Routing",
    description:
      "Automatically selects the optimal Claude model (Haiku, Sonnet, Opus) based on task complexity, saving 20-40% on costs.",
  },
  {
    title: "Pre-built Templates",
    description:
      "Production-tested prompt templates for common use cases: RAG, extraction, classification, code review, and more.",
  },
  {
    title: "Cost & Performance Analytics",
    description:
      "Real-time dashboards showing usage, costs, and optimization recommendations.",
  },
  {
    title: "Evaluation Harness",
    description:
      "Compare outputs across models with LLM-as-judge scoring to make data-driven decisions.",
  },
];

export default function DocsPage() {
  return (
    <div className="flex flex-col">
      <Header
        title="Documentation"
        description="Everything you need to build with Claude Partner Accelerator"
      />

      <div className="flex-1 p-6 space-y-8 max-w-5xl">
        {/* Hero Section */}
        <Card className="bg-gradient-to-br from-primary/10 to-primary/5 border-primary/20">
          <CardContent className="pt-6">
            <div className="flex items-start gap-4">
              <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                <Zap className="h-6 w-6" />
              </div>
              <div>
                <h2 className="text-xl font-semibold">
                  Welcome to Claude Partner Accelerator
                </h2>
                <p className="text-muted-foreground mt-1">
                  An open-source toolkit for intelligent model routing, prompt
                  templates, and cost analytics for Claude AI.
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Documentation Sections */}
        <div>
          <h3 className="text-lg font-semibold mb-4">Documentation</h3>
          <div className="grid gap-4 md:grid-cols-3">
            {docSections.map((section) => (
              <Link key={section.href} href={section.href}>
                <Card className="h-full transition-colors hover:bg-muted/50 cursor-pointer">
                  <CardHeader>
                    <div className="flex items-start justify-between">
                      <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                        <section.icon className="h-5 w-5 text-primary" />
                      </div>
                      <Badge variant={section.badgeVariant}>
                        {section.badge}
                      </Badge>
                    </div>
                    <CardTitle className="text-base mt-3">
                      {section.title}
                    </CardTitle>
                    <CardDescription>{section.description}</CardDescription>
                  </CardHeader>
                  <CardContent className="pt-0">
                    <div className="flex items-center text-sm text-primary">
                      Learn more
                      <ArrowRight className="h-4 w-4 ml-1" />
                    </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        </div>

        {/* Quick Links */}
        <div>
          <h3 className="text-lg font-semibold mb-4">Quick Links</h3>
          <div className="grid gap-4 md:grid-cols-3">
            {quickLinks.map((link) => (
              <Link key={link.href} href={link.href}>
                <Card className="transition-colors hover:bg-muted/50 cursor-pointer">
                  <CardContent className="pt-6">
                    <div className="flex items-center gap-3">
                      <link.icon className="h-5 w-5 text-muted-foreground" />
                      <div>
                        <p className="font-medium text-sm">{link.title}</p>
                        <p className="text-xs text-muted-foreground">
                          {link.description}
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </Link>
            ))}
          </div>
        </div>

        {/* Key Features */}
        <div>
          <h3 className="text-lg font-semibold mb-4">Key Features</h3>
          <Card>
            <CardContent className="pt-6">
              <div className="grid gap-6 md:grid-cols-2">
                {features.map((feature, i) => (
                  <div key={i} className="flex gap-3">
                    <CheckCircle2 className="h-5 w-5 text-green-500 shrink-0 mt-0.5" />
                    <div>
                      <p className="font-medium text-sm">{feature.title}</p>
                      <p className="text-xs text-muted-foreground mt-1">
                        {feature.description}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Target Users */}
        <div>
          <h3 className="text-lg font-semibold mb-4">Who This is For</h3>
          <Card>
            <CardContent className="pt-6">
              <div className="grid gap-4 md:grid-cols-3">
                <div className="text-center p-4">
                  <div className="font-semibold">GSI Consultants</div>
                  <p className="text-xs text-muted-foreground mt-1">
                    Accenture, Deloitte, etc. building client solutions
                  </p>
                </div>
                <div className="text-center p-4 border-x">
                  <div className="font-semibold">Cloud Partner SAs</div>
                  <p className="text-xs text-muted-foreground mt-1">
                    AWS/GCP solution architects needing reference implementations
                  </p>
                </div>
                <div className="text-center p-4">
                  <div className="font-semibold">Enterprise Developers</div>
                  <p className="text-xs text-muted-foreground mt-1">
                    Internal teams needing best practices and cost control
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
