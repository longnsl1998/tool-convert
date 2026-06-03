import { useState } from "react";
import { Download, Copy, Check, RotateCcw } from "lucide-react";
import { copyToClipboard, downloadFile } from "../lib/utils";

interface ActionBarProps {
  markdown: string;
  filename: string;
  onReset: () => void;
}

export default function ActionBar({ markdown, filename, onReset }: ActionBarProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    const ok = await copyToClipboard(markdown);
    if (ok) {
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const handleDownload = () => {
    downloadFile(markdown, filename);
  };

  return (
    <div className="flex flex-wrap items-center gap-3">
      <button
        onClick={handleDownload}
        className="inline-flex items-center gap-2 rounded-lg bg-blue-600 px-5 py-2.5 text-sm font-medium text-white shadow-sm hover:bg-blue-700 active:bg-blue-800 transition-colors"
      >
        <Download className="w-4 h-4" />
        Tải .md
      </button>

      <button
        onClick={handleCopy}
        className="inline-flex items-center gap-2 rounded-lg border border-slate-200 bg-white px-5 py-2.5 text-sm font-medium text-slate-700 shadow-sm hover:bg-slate-50 active:bg-slate-100 transition-colors"
      >
        {copied ? (
          <>
            <Check className="w-4 h-4 text-green-500" />
            <span className="text-green-600">Đã copy!</span>
          </>
        ) : (
          <>
            <Copy className="w-4 h-4" />
            Copy Markdown
          </>
        )}
      </button>

      <button
        onClick={onReset}
        className="inline-flex items-center gap-2 rounded-lg px-4 py-2.5 text-sm font-medium text-slate-500 hover:text-slate-700 hover:bg-slate-100 transition-colors"
      >
        <RotateCcw className="w-4 h-4" />
        Convert file khác
      </button>
    </div>
  );
}
