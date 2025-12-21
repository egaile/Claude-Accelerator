"use client";

import { useState } from "react";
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
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Building2,
  Stethoscope,
  ShoppingCart,
  Scale,
  Cpu,
  FileText,
  ArrowRight,
  Clock,
  Zap,
} from "lucide-react";

const industries = [
  { id: "all", label: "All Industries" },
  { id: "financial", label: "Financial Services" },
  { id: "healthcare", label: "Healthcare" },
  { id: "retail", label: "Retail & E-commerce" },
  { id: "legal", label: "Legal" },
  { id: "technology", label: "Technology" },
];

const useCases = [
  {
    id: 1,
    title: "Document Q&A for Compliance",
    description:
      "Answer questions about regulatory documents with citations, helping compliance teams quickly find relevant policies.",
    industry: "financial",
    icon: Building2,
    template: "rag_qa_v1",
    recommendedModel: "sonnet",
    difficulty: "Moderate",
    metrics: {
      timeSaved: "60%",
      costSavings: "35%",
    },
  },
  {
    id: 2,
    title: "Clinical Note Summarization",
    description:
      "Summarize patient clinical notes for quick physician review, maintaining HIPAA compliance.",
    industry: "healthcare",
    icon: Stethoscope,
    template: "summarization_v1",
    recommendedModel: "sonnet",
    difficulty: "Moderate",
    metrics: {
      timeSaved: "70%",
      costSavings: "25%",
    },
  },
  {
    id: 3,
    title: "Product Review Classification",
    description:
      "Automatically categorize customer reviews by sentiment and topic for actionable insights.",
    industry: "retail",
    icon: ShoppingCart,
    template: "classification_v1",
    recommendedModel: "haiku",
    difficulty: "Easy",
    metrics: {
      timeSaved: "80%",
      costSavings: "45%",
    },
  },
  {
    id: 4,
    title: "Contract Data Extraction",
    description:
      "Extract key terms, dates, and obligations from legal contracts into structured data.",
    industry: "legal",
    icon: Scale,
    template: "extraction_v1",
    recommendedModel: "sonnet",
    difficulty: "Moderate",
    metrics: {
      timeSaved: "75%",
      costSavings: "30%",
    },
  },
  {
    id: 5,
    title: "Code Review Automation",
    description:
      "Analyze pull requests for bugs, security issues, and code quality improvements.",
    industry: "technology",
    icon: Cpu,
    template: "code_review_v1",
    recommendedModel: "sonnet",
    difficulty: "Advanced",
    metrics: {
      timeSaved: "50%",
      costSavings: "20%",
    },
  },
  {
    id: 6,
    title: "Insurance Claim Processing",
    description:
      "Extract and validate information from insurance claim documents for faster processing.",
    industry: "financial",
    icon: FileText,
    template: "extraction_v1",
    recommendedModel: "haiku",
    difficulty: "Easy",
    metrics: {
      timeSaved: "65%",
      costSavings: "40%",
    },
  },
  {
    id: 7,
    title: "Medical Record Extraction",
    description:
      "Extract structured patient data from unstructured medical records for EHR systems.",
    industry: "healthcare",
    icon: Stethoscope,
    template: "extraction_v1",
    recommendedModel: "sonnet",
    difficulty: "Advanced",
    metrics: {
      timeSaved: "70%",
      costSavings: "25%",
    },
  },
  {
    id: 8,
    title: "Customer Support Triage",
    description:
      "Classify incoming support tickets by urgency and category for efficient routing.",
    industry: "retail",
    icon: ShoppingCart,
    template: "classification_v1",
    recommendedModel: "haiku",
    difficulty: "Easy",
    metrics: {
      timeSaved: "85%",
      costSavings: "50%",
    },
  },
];

const getModelBadgeStyle = (model: string) => {
  switch (model) {
    case "haiku":
      return "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400";
    case "sonnet":
      return "bg-blue-100 text-blue-800 dark:bg-blue-900/30 dark:text-blue-400";
    case "opus":
      return "bg-purple-100 text-purple-800 dark:bg-purple-900/30 dark:text-purple-400";
    default:
      return "";
  }
};

const getDifficultyStyle = (difficulty: string) => {
  switch (difficulty) {
    case "Easy":
      return "bg-green-100 text-green-800 dark:bg-green-900/30 dark:text-green-400";
    case "Moderate":
      return "bg-yellow-100 text-yellow-800 dark:bg-yellow-900/30 dark:text-yellow-400";
    case "Advanced":
      return "bg-orange-100 text-orange-800 dark:bg-orange-900/30 dark:text-orange-400";
    default:
      return "";
  }
};

export default function UseCasesPage() {
  const [selectedIndustry, setSelectedIndustry] = useState("all");

  const filteredUseCases =
    selectedIndustry === "all"
      ? useCases
      : useCases.filter((uc) => uc.industry === selectedIndustry);

  return (
    <div className="flex flex-col">
      <Header
        title="Use Cases"
        description="Real-world examples across different industries"
      />

      <div className="flex-1 p-6 space-y-6 max-w-5xl">
        {/* Filter */}
        <div className="flex items-center gap-4">
          <span className="text-sm text-muted-foreground">Filter by industry:</span>
          <Select value={selectedIndustry} onValueChange={setSelectedIndustry}>
            <SelectTrigger className="w-[200px]">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {industries.map((industry) => (
                <SelectItem key={industry.id} value={industry.id}>
                  {industry.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Badge variant="outline">{filteredUseCases.length} use cases</Badge>
        </div>

        {/* Use Cases Grid */}
        <div className="grid gap-6 md:grid-cols-2">
          {filteredUseCases.map((useCase) => (
            <Card key={useCase.id} className="flex flex-col">
              <CardHeader>
                <div className="flex items-start justify-between">
                  <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary/10">
                    <useCase.icon className="h-5 w-5 text-primary" />
                  </div>
                  <div className="flex gap-2">
                    <Badge className={getModelBadgeStyle(useCase.recommendedModel)}>
                      {useCase.recommendedModel.charAt(0).toUpperCase() +
                        useCase.recommendedModel.slice(1)}
                    </Badge>
                    <Badge className={getDifficultyStyle(useCase.difficulty)}>
                      {useCase.difficulty}
                    </Badge>
                  </div>
                </div>
                <CardTitle className="text-base mt-3">{useCase.title}</CardTitle>
                <CardDescription>{useCase.description}</CardDescription>
              </CardHeader>
              <CardContent className="flex-1 flex flex-col justify-end">
                {/* Metrics */}
                <div className="flex gap-4 mb-4">
                  <div className="flex items-center gap-2 text-sm">
                    <Clock className="h-4 w-4 text-muted-foreground" />
                    <span className="text-muted-foreground">Time saved:</span>
                    <span className="font-medium text-green-600 dark:text-green-400">
                      {useCase.metrics.timeSaved}
                    </span>
                  </div>
                  <div className="flex items-center gap-2 text-sm">
                    <Zap className="h-4 w-4 text-muted-foreground" />
                    <span className="text-muted-foreground">Cost savings:</span>
                    <span className="font-medium text-green-600 dark:text-green-400">
                      {useCase.metrics.costSavings}
                    </span>
                  </div>
                </div>

                {/* CTA */}
                <Link href={`/templates/${useCase.template}`}>
                  <Button variant="outline" className="w-full">
                    Try Template
                    <ArrowRight className="h-4 w-4 ml-2" />
                  </Button>
                </Link>
              </CardContent>
            </Card>
          ))}
        </div>

        {/* No Results */}
        {filteredUseCases.length === 0 && (
          <Card className="flex flex-col items-center justify-center py-12">
            <p className="text-muted-foreground">
              No use cases found for this industry.
            </p>
            <Button
              variant="outline"
              className="mt-4"
              onClick={() => setSelectedIndustry("all")}
            >
              Show all use cases
            </Button>
          </Card>
        )}

        {/* Custom Use Case CTA */}
        <Card className="bg-muted/50">
          <CardContent className="pt-6">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="font-semibold">Have a different use case?</h3>
                <p className="text-sm text-muted-foreground mt-1">
                  Create a custom template tailored to your specific needs.
                </p>
              </div>
              <Link href="/templates">
                <Button>
                  Browse Templates
                  <ArrowRight className="h-4 w-4 ml-2" />
                </Button>
              </Link>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
