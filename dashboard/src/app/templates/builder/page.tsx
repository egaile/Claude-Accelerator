"use client";

import { useState, useCallback, useEffect } from "react";
import { useRouter } from "next/navigation";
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
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Badge } from "@/components/ui/badge";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Switch } from "@/components/ui/switch";
import { Separator } from "@/components/ui/separator";
import {
  ArrowLeft,
  Plus,
  Trash2,
  AlertCircle,
  AlertTriangle,
  CheckCircle2,
  Loader2,
  Save,
  Eye,
  Code2,
} from "lucide-react";
import { createTemplate, validateTemplate } from "@/lib/api";
import type { TemplateParameterInput } from "@/types";
import { cn } from "@/lib/utils";

const categories = [
  { value: "extraction", label: "Extraction" },
  { value: "classification", label: "Classification" },
  { value: "summarization", label: "Summarization" },
  { value: "generation", label: "Generation" },
  { value: "code", label: "Code" },
  { value: "reasoning", label: "Reasoning" },
  { value: "conversation", label: "Conversation" },
  { value: "custom", label: "Custom" },
];

const models = [
  { value: "claude-3-haiku-20240307", label: "Claude 3 Haiku", tier: "haiku" },
  { value: "claude-sonnet-4-20250514", label: "Claude Sonnet 4", tier: "sonnet" },
  { value: "claude-opus-4-20250514", label: "Claude Opus 4", tier: "opus" },
];

const parameterTypes = [
  { value: "string", label: "String" },
  { value: "enum", label: "Enum (Choice)" },
  { value: "boolean", label: "Boolean" },
  { value: "list", label: "List" },
  { value: "object", label: "Object (JSON)" },
];

interface FormData {
  id: string;
  name: string;
  description: string;
  category: string;
  recommended_model: string;
  version: string;
  parameters: TemplateParameterInput[];
  system_prompt: string;
  user_prompt: string;
}

const defaultFormData: FormData = {
  id: "",
  name: "",
  description: "",
  category: "custom",
  recommended_model: "claude-sonnet-4-20250514",
  version: "1.0",
  parameters: [],
  system_prompt: "",
  user_prompt: "",
};

export default function TemplateBuilderPage() {
  const router = useRouter();
  const [formData, setFormData] = useState<FormData>(defaultFormData);
  const [errors, setErrors] = useState<string[]>([]);
  const [warnings, setWarnings] = useState<string[]>([]);
  const [isValidating, setIsValidating] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [showPreview, setShowPreview] = useState(false);
  const [previewContent, setPreviewContent] = useState<{
    system_prompt: string;
    user_prompt: string;
  } | null>(null);

  // Auto-generate ID from name
  useEffect(() => {
    if (formData.name && !formData.id) {
      const generatedId = formData.name
        .toLowerCase()
        .replace(/[^a-z0-9]+/g, "_")
        .replace(/^_|_$/g, "");
      setFormData((prev) => ({ ...prev, id: generatedId + "_v1" }));
    }
  }, [formData.name, formData.id]);

  // Validate template
  const handleValidate = useCallback(async () => {
    if (!formData.system_prompt && !formData.user_prompt) {
      setErrors(["At least one prompt is required"]);
      return;
    }

    setIsValidating(true);
    try {
      // Create test values for preview
      const testValues: Record<string, unknown> = {};
      formData.parameters.forEach((p) => {
        if (p.type === "string") testValues[p.name] = `[${p.name}]`;
        else if (p.type === "enum" && p.options?.length)
          testValues[p.name] = p.options[0];
        else if (p.type === "boolean") testValues[p.name] = true;
        else if (p.type === "list") testValues[p.name] = ["item1", "item2"];
        else if (p.type === "object") testValues[p.name] = { key: "value" };
      });

      const result = await validateTemplate({
        system_prompt: formData.system_prompt,
        user_prompt: formData.user_prompt,
        parameters: formData.parameters,
        test_values: testValues,
      });

      setErrors(result.errors);
      setWarnings(result.warnings);
      if (result.rendered_preview) {
        setPreviewContent(result.rendered_preview);
        setShowPreview(true);
      }
    } catch (error) {
      setErrors([`Validation failed: ${error}`]);
    } finally {
      setIsValidating(false);
    }
  }, [formData]);

  // Save template
  const handleSave = async () => {
    // Basic validation
    if (!formData.id) {
      setErrors(["Template ID is required"]);
      return;
    }
    if (!formData.name) {
      setErrors(["Template name is required"]);
      return;
    }
    if (!formData.system_prompt && !formData.user_prompt) {
      setErrors(["At least one prompt is required"]);
      return;
    }

    setIsSaving(true);
    try {
      await createTemplate({
        id: formData.id,
        name: formData.name,
        description: formData.description || undefined,
        category: formData.category,
        recommended_model: formData.recommended_model,
        version: formData.version,
        parameters: formData.parameters,
        system_prompt: formData.system_prompt,
        user_prompt: formData.user_prompt,
      });

      router.push(`/templates/${formData.id}`);
    } catch (error: unknown) {
      const message = error instanceof Error ? error.message : String(error);
      setErrors([`Failed to save template: ${message}`]);
    } finally {
      setIsSaving(false);
    }
  };

  // Add a new parameter
  const addParameter = () => {
    setFormData((prev) => ({
      ...prev,
      parameters: [
        ...prev.parameters,
        {
          name: "",
          type: "string",
          required: true,
          description: "",
        },
      ],
    }));
  };

  // Remove a parameter
  const removeParameter = (index: number) => {
    setFormData((prev) => ({
      ...prev,
      parameters: prev.parameters.filter((_, i) => i !== index),
    }));
  };

  // Update a parameter
  const updateParameter = (
    index: number,
    field: keyof TemplateParameterInput,
    value: unknown
  ) => {
    setFormData((prev) => ({
      ...prev,
      parameters: prev.parameters.map((p, i) =>
        i === index ? { ...p, [field]: value } : p
      ),
    }));
  };

  // Insert variable at cursor
  const insertVariable = (
    field: "system_prompt" | "user_prompt",
    varName: string
  ) => {
    const textarea = document.getElementById(field) as HTMLTextAreaElement;
    if (textarea) {
      const start = textarea.selectionStart;
      const end = textarea.selectionEnd;
      const text = formData[field];
      const newText = text.substring(0, start) + `{{ ${varName} }}` + text.substring(end);
      setFormData((prev) => ({ ...prev, [field]: newText }));
      // Reset cursor position
      setTimeout(() => {
        textarea.focus();
        textarea.setSelectionRange(start + varName.length + 6, start + varName.length + 6);
      }, 0);
    }
  };

  return (
    <div className="flex flex-col">
      <Header
        title="Template Builder"
        description="Create a new custom prompt template"
      />

      <div className="flex-1 p-6 space-y-6 max-w-5xl">
        {/* Back button */}
        <Link href="/templates">
          <Button variant="ghost" size="sm">
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Templates
          </Button>
        </Link>

        {/* Validation Messages */}
        {(errors.length > 0 || warnings.length > 0) && (
          <Card className={cn(
            errors.length > 0
              ? "border-red-200 dark:border-red-900/50 bg-red-50/50 dark:bg-red-900/10"
              : "border-yellow-200 dark:border-yellow-900/50 bg-yellow-50/50 dark:bg-yellow-900/10"
          )}>
            <CardContent className="pt-6">
              <div className="space-y-2">
                {errors.map((error, i) => (
                  <div key={i} className="flex items-center gap-2 text-sm text-red-600 dark:text-red-400">
                    <AlertCircle className="h-4 w-4" />
                    {error}
                  </div>
                ))}
                {warnings.map((warning, i) => (
                  <div key={i} className="flex items-center gap-2 text-sm text-yellow-600 dark:text-yellow-400">
                    <AlertTriangle className="h-4 w-4" />
                    {warning}
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        )}

        <div className="grid gap-6 lg:grid-cols-2">
          {/* Metadata Section */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Template Metadata</CardTitle>
              <CardDescription>
                Basic information about your template
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="name">Name *</Label>
                <Input
                  id="name"
                  placeholder="My Custom Template"
                  value={formData.name}
                  onChange={(e) =>
                    setFormData((prev) => ({ ...prev, name: e.target.value }))
                  }
                />
              </div>

              <div className="space-y-2">
                <Label htmlFor="id">ID *</Label>
                <Input
                  id="id"
                  placeholder="my_custom_template_v1"
                  value={formData.id}
                  onChange={(e) =>
                    setFormData((prev) => ({
                      ...prev,
                      id: e.target.value.toLowerCase().replace(/[^a-z0-9_]/g, "_"),
                    }))
                  }
                />
                <p className="text-xs text-muted-foreground">
                  Lowercase letters, numbers, and underscores only
                </p>
              </div>

              <div className="space-y-2">
                <Label htmlFor="description">Description</Label>
                <Textarea
                  id="description"
                  placeholder="Describe what this template does..."
                  value={formData.description}
                  onChange={(e) =>
                    setFormData((prev) => ({ ...prev, description: e.target.value }))
                  }
                  rows={2}
                />
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div className="space-y-2">
                  <Label>Category</Label>
                  <Select
                    value={formData.category}
                    onValueChange={(value) =>
                      setFormData((prev) => ({ ...prev, category: value }))
                    }
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {categories.map((cat) => (
                        <SelectItem key={cat.value} value={cat.value}>
                          {cat.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <Label>Recommended Model</Label>
                  <Select
                    value={formData.recommended_model}
                    onValueChange={(value) =>
                      setFormData((prev) => ({ ...prev, recommended_model: value }))
                    }
                  >
                    <SelectTrigger>
                      <SelectValue />
                    </SelectTrigger>
                    <SelectContent>
                      {models.map((model) => (
                        <SelectItem key={model.value} value={model.value}>
                          {model.label}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <div className="space-y-2">
                <Label htmlFor="version">Version</Label>
                <Input
                  id="version"
                  placeholder="1.0"
                  value={formData.version}
                  onChange={(e) =>
                    setFormData((prev) => ({ ...prev, version: e.target.value }))
                  }
                />
              </div>
            </CardContent>
          </Card>

          {/* Parameters Section */}
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div>
                  <CardTitle className="text-base">Parameters</CardTitle>
                  <CardDescription>
                    Define variables for your template
                  </CardDescription>
                </div>
                <Button size="sm" onClick={addParameter}>
                  <Plus className="h-4 w-4 mr-1" />
                  Add
                </Button>
              </div>
            </CardHeader>
            <CardContent className="space-y-4">
              {formData.parameters.length === 0 ? (
                <p className="text-sm text-muted-foreground text-center py-4">
                  No parameters defined yet. Click "Add" to create one.
                </p>
              ) : (
                formData.parameters.map((param, index) => (
                  <div
                    key={index}
                    className="p-4 rounded-lg border space-y-3"
                  >
                    <div className="flex items-center justify-between">
                      <Badge variant="outline">Parameter {index + 1}</Badge>
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => removeParameter(index)}
                      >
                        <Trash2 className="h-4 w-4 text-red-500" />
                      </Button>
                    </div>

                    <div className="grid gap-3 sm:grid-cols-2">
                      <div className="space-y-1">
                        <Label className="text-xs">Name</Label>
                        <Input
                          placeholder="parameter_name"
                          value={param.name}
                          onChange={(e) =>
                            updateParameter(
                              index,
                              "name",
                              e.target.value.replace(/[^a-z0-9_]/gi, "_")
                            )
                          }
                        />
                      </div>
                      <div className="space-y-1">
                        <Label className="text-xs">Type</Label>
                        <Select
                          value={param.type}
                          onValueChange={(value) =>
                            updateParameter(index, "type", value)
                          }
                        >
                          <SelectTrigger>
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            {parameterTypes.map((type) => (
                              <SelectItem key={type.value} value={type.value}>
                                {type.label}
                              </SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    </div>

                    {param.type === "enum" && (
                      <div className="space-y-1">
                        <Label className="text-xs">Options (comma-separated)</Label>
                        <Input
                          placeholder="option1, option2, option3"
                          value={param.options?.join(", ") || ""}
                          onChange={(e) =>
                            updateParameter(
                              index,
                              "options",
                              e.target.value.split(",").map((s) => s.trim()).filter(Boolean)
                            )
                          }
                        />
                      </div>
                    )}

                    <div className="space-y-1">
                      <Label className="text-xs">Description</Label>
                      <Input
                        placeholder="What this parameter is for..."
                        value={param.description || ""}
                        onChange={(e) =>
                          updateParameter(index, "description", e.target.value)
                        }
                      />
                    </div>

                    <div className="flex items-center gap-2">
                      <Switch
                        checked={param.required}
                        onCheckedChange={(checked) =>
                          updateParameter(index, "required", checked)
                        }
                      />
                      <Label className="text-xs">Required</Label>
                    </div>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>

        {/* Prompts Section */}
        <Card>
          <CardHeader>
            <CardTitle className="text-base">Prompts</CardTitle>
            <CardDescription>
              Define your system and user prompts. Use{" "}
              <code className="bg-muted px-1 rounded">{"{{ variable_name }}"}</code>{" "}
              to insert parameters.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            {/* Variable insertion buttons */}
            {formData.parameters.length > 0 && (
              <div className="flex flex-wrap gap-2">
                <span className="text-sm text-muted-foreground">
                  Insert variable:
                </span>
                {formData.parameters
                  .filter((p) => p.name)
                  .map((p) => (
                    <Button
                      key={p.name}
                      variant="outline"
                      size="sm"
                      className="h-7 text-xs"
                      onClick={() => {
                        // Default to user_prompt
                        insertVariable("user_prompt", p.name);
                      }}
                    >
                      <Code2 className="h-3 w-3 mr-1" />
                      {p.name}
                    </Button>
                  ))}
              </div>
            )}

            <div className="grid gap-6 lg:grid-cols-2">
              <div className="space-y-2">
                <Label htmlFor="system_prompt">System Prompt</Label>
                <Textarea
                  id="system_prompt"
                  placeholder="You are a helpful assistant that..."
                  value={formData.system_prompt}
                  onChange={(e) =>
                    setFormData((prev) => ({
                      ...prev,
                      system_prompt: e.target.value,
                    }))
                  }
                  rows={12}
                  className="font-mono text-sm"
                />
                <p className="text-xs text-muted-foreground">
                  Sets the AI's behavior and context
                </p>
              </div>

              <div className="space-y-2">
                <Label htmlFor="user_prompt">User Prompt *</Label>
                <Textarea
                  id="user_prompt"
                  placeholder="Please analyze the following: {{ input_text }}"
                  value={formData.user_prompt}
                  onChange={(e) =>
                    setFormData((prev) => ({
                      ...prev,
                      user_prompt: e.target.value,
                    }))
                  }
                  rows={12}
                  className="font-mono text-sm"
                />
                <p className="text-xs text-muted-foreground">
                  The main instruction with variable placeholders
                </p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Preview Section */}
        {showPreview && previewContent && (
          <Card>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <CheckCircle2 className="h-5 w-5 text-green-500" />
                  <CardTitle className="text-base">Preview</CardTitle>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => setShowPreview(false)}
                >
                  Hide
                </Button>
              </div>
              <CardDescription>
                Rendered prompts with sample values
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-4 lg:grid-cols-2">
                <div>
                  <Label className="text-xs text-muted-foreground">
                    System Prompt
                  </Label>
                  <pre className="mt-1 p-3 bg-muted rounded-lg text-sm whitespace-pre-wrap overflow-x-auto">
                    {previewContent.system_prompt || "(empty)"}
                  </pre>
                </div>
                <div>
                  <Label className="text-xs text-muted-foreground">
                    User Prompt
                  </Label>
                  <pre className="mt-1 p-3 bg-muted rounded-lg text-sm whitespace-pre-wrap overflow-x-auto">
                    {previewContent.user_prompt || "(empty)"}
                  </pre>
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Actions */}
        <div className="flex items-center justify-between pt-4">
          <Button
            variant="outline"
            onClick={handleValidate}
            disabled={isValidating}
          >
            {isValidating ? (
              <>
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                Validating...
              </>
            ) : (
              <>
                <Eye className="h-4 w-4 mr-2" />
                Validate & Preview
              </>
            )}
          </Button>

          <Button onClick={handleSave} disabled={isSaving}>
            {isSaving ? (
              <>
                <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                Saving...
              </>
            ) : (
              <>
                <Save className="h-4 w-4 mr-2" />
                Save Template
              </>
            )}
          </Button>
        </div>
      </div>
    </div>
  );
}
