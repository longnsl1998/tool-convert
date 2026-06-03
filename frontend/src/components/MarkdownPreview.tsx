import { useState, useMemo } from "react";
import { marked } from "marked";
import { Eye, Code2 } from "lucide-react";
import { cn } from "../lib/utils";

interface MarkdownPreviewProps {
  markdown: string;
}

type Tab = "preview" | "raw";

// Bật GFM (tables, strikethrough, task lists)
marked.setOptions({ gfm: true });

export default function MarkdownPreview({ markdown }: MarkdownPreviewProps) {
  const [activeTab, setActiveTab] = useState<Tab>("preview");

  // Convert markdown → HTML một lần, memoize theo markdown content
  const html = useMemo(() => {
    try {
      return marked.parse(markdown, { async: false }) as string;
    } catch {
      return `<p style="color:red">Lỗi render markdown</p>`;
    }
  }, [markdown]);

  const tabs: { key: Tab; label: string; icon: React.ReactNode }[] = [
    { key: "preview", label: "Preview", icon: <Eye className="w-4 h-4" /> },
    { key: "raw", label: "Raw Markdown", icon: <Code2 className="w-4 h-4" /> },
  ];

  return (
    <div className="flex flex-col rounded-xl border border-slate-200 bg-white shadow-sm overflow-hidden">
      {/* Tab bar */}
      <div className="flex items-center border-b border-slate-200 bg-slate-50/80 px-1">
        {tabs.map((tab) => (
          <button
            key={tab.key}
            onClick={() => setActiveTab(tab.key)}
            className={cn(
              "flex items-center gap-2 px-4 py-2.5 text-sm font-medium transition-colors relative",
              activeTab === tab.key
                ? "text-blue-600"
                : "text-slate-500 hover:text-slate-700"
            )}
          >
            {tab.icon}
            {tab.label}
            {activeTab === tab.key && (
              <span className="absolute bottom-0 left-2 right-2 h-0.5 bg-blue-600 rounded-full" />
            )}
          </button>
        ))}
      </div>

      {/* Content */}
      <div className="flex-1 overflow-auto max-h-[600px]">
        {activeTab === "preview" ? (
          <div
            className="markdown-body p-6"
            dangerouslySetInnerHTML={{ __html: html }}
          />
        ) : (
          <pre className="p-6 text-sm text-slate-700 bg-slate-50 whitespace-pre-wrap break-words font-mono leading-relaxed overflow-auto">
            {markdown}
          </pre>
        )}
      </div>
    </div>
  );
}
