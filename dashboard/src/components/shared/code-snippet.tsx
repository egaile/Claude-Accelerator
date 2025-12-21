"use client";

import { useState } from "react";
import { Highlight, themes } from "prism-react-renderer";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Check, Copy, Code2 } from "lucide-react";
import { toast } from "sonner";
import {
  generateCode,
  generateAllCode,
  type CodeConfig,
  type Language,
  LANGUAGE_LABELS,
} from "@/lib/code-generators";
import { useTheme } from "next-themes";

interface CodeSnippetProps {
  config: CodeConfig;
  title?: string;
  languages?: Language[];
  defaultLanguage?: Language;
  showTitle?: boolean;
  collapsible?: boolean;
}

export function CodeSnippet({
  config,
  title,
  languages = ["python", "curl", "javascript"],
  defaultLanguage = "python",
  showTitle = true,
  collapsible = false,
}: CodeSnippetProps) {
  const [copied, setCopied] = useState(false);
  const [activeLanguage, setActiveLanguage] = useState<Language>(defaultLanguage);
  const [isExpanded, setIsExpanded] = useState(!collapsible);
  const { resolvedTheme } = useTheme();

  const allCode = generateAllCode(config);
  const currentCode = allCode[activeLanguage];

  const handleCopy = async () => {
    await navigator.clipboard.writeText(currentCode);
    setCopied(true);
    toast.success("Copied to clipboard");
    setTimeout(() => setCopied(false), 2000);
  };

  const getPrismLanguage = (lang: Language): string => {
    switch (lang) {
      case "python":
        return "python";
      case "curl":
        return "bash";
      case "javascript":
        return "javascript";
      case "typescript":
        return "typescript";
      default:
        return "javascript";
    }
  };

  const content = (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <Tabs
          value={activeLanguage}
          onValueChange={(v) => setActiveLanguage(v as Language)}
        >
          <TabsList className="h-8">
            {languages.map((lang) => (
              <TabsTrigger key={lang} value={lang} className="text-xs px-2 h-6">
                {LANGUAGE_LABELS[lang]}
              </TabsTrigger>
            ))}
          </TabsList>
        </Tabs>
        <Button
          variant="ghost"
          size="icon"
          className="h-8 w-8"
          onClick={handleCopy}
        >
          {copied ? (
            <Check className="h-4 w-4 text-green-500" />
          ) : (
            <Copy className="h-4 w-4" />
          )}
        </Button>
      </div>

      <div className="rounded-md border bg-muted/50 overflow-hidden">
        <Highlight
          theme={resolvedTheme === "dark" ? themes.nightOwl : themes.github}
          code={currentCode.trim()}
          language={getPrismLanguage(activeLanguage)}
        >
          {({ className, style, tokens, getLineProps, getTokenProps }) => (
            <pre
              className={`${className} p-4 overflow-x-auto text-sm`}
              style={{ ...style, background: "transparent" }}
            >
              {tokens.map((line, i) => (
                <div key={i} {...getLineProps({ line })}>
                  {line.map((token, key) => (
                    <span key={key} {...getTokenProps({ token })} />
                  ))}
                </div>
              ))}
            </pre>
          )}
        </Highlight>
      </div>
    </div>
  );

  if (!showTitle) {
    return content;
  }

  if (collapsible) {
    return (
      <Card>
        <CardHeader
          className="cursor-pointer py-3"
          onClick={() => setIsExpanded(!isExpanded)}
        >
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Code2 className="h-4 w-4 text-primary" />
              <CardTitle className="text-sm">
                {title || config.description || "Code Snippet"}
              </CardTitle>
            </div>
            <span className="text-xs text-muted-foreground">
              {isExpanded ? "Click to collapse" : "Click to expand"}
            </span>
          </div>
        </CardHeader>
        {isExpanded && <CardContent className="pt-0">{content}</CardContent>}
      </Card>
    );
  }

  return (
    <Card>
      <CardHeader className="py-3">
        <div className="flex items-center gap-2">
          <Code2 className="h-4 w-4 text-primary" />
          <CardTitle className="text-sm">
            {title || config.description || "Code Snippet"}
          </CardTitle>
        </div>
      </CardHeader>
      <CardContent className="pt-0">{content}</CardContent>
    </Card>
  );
}

/**
 * Inline code snippet without card wrapper
 */
export function InlineCodeSnippet({
  config,
  languages = ["python", "curl", "javascript"],
  defaultLanguage = "python",
}: Omit<CodeSnippetProps, "title" | "showTitle" | "collapsible">) {
  return (
    <CodeSnippet
      config={config}
      languages={languages}
      defaultLanguage={defaultLanguage}
      showTitle={false}
    />
  );
}

/**
 * Simple single-language code display with copy button
 */
interface SimpleCodeProps {
  code: string;
  language?: string;
  title?: string;
}

export function SimpleCode({ code, language = "bash", title }: SimpleCodeProps) {
  const [copied, setCopied] = useState(false);
  const { resolvedTheme } = useTheme();

  const handleCopy = async () => {
    await navigator.clipboard.writeText(code);
    setCopied(true);
    toast.success("Copied to clipboard");
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="space-y-2">
      {title && (
        <div className="flex items-center justify-between">
          <span className="text-sm font-medium">{title}</span>
          <Button
            variant="ghost"
            size="icon"
            className="h-7 w-7"
            onClick={handleCopy}
          >
            {copied ? (
              <Check className="h-3.5 w-3.5 text-green-500" />
            ) : (
              <Copy className="h-3.5 w-3.5" />
            )}
          </Button>
        </div>
      )}
      <div className="rounded-md border bg-muted/50 overflow-hidden relative group">
        {!title && (
          <Button
            variant="ghost"
            size="icon"
            className="h-7 w-7 absolute right-2 top-2 opacity-0 group-hover:opacity-100 transition-opacity"
            onClick={handleCopy}
          >
            {copied ? (
              <Check className="h-3.5 w-3.5 text-green-500" />
            ) : (
              <Copy className="h-3.5 w-3.5" />
            )}
          </Button>
        )}
        <Highlight
          theme={resolvedTheme === "dark" ? themes.nightOwl : themes.github}
          code={code.trim()}
          language={language}
        >
          {({ className, style, tokens, getLineProps, getTokenProps }) => (
            <pre
              className={`${className} p-4 overflow-x-auto text-sm`}
              style={{ ...style, background: "transparent" }}
            >
              {tokens.map((line, i) => (
                <div key={i} {...getLineProps({ line })}>
                  {line.map((token, key) => (
                    <span key={key} {...getTokenProps({ token })} />
                  ))}
                </div>
              ))}
            </pre>
          )}
        </Highlight>
      </div>
    </div>
  );
}
