import { useCallback, useState } from "react";
import { toast } from "sonner";
import DropZone from "../components/DropZone";
import FileInfo from "../components/FileInfo";
import LoadingState from "../components/LoadingState";
import MarkdownPreview from "../components/MarkdownPreview";
import ActionBar from "../components/ActionBar";
import { convertFile, type ConvertResult } from "../lib/api";

type Status = "idle" | "loading" | "done" | "error";

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<Status>("idle");
  const [result, setResult] = useState<ConvertResult | null>(null);
  const [errorMsg, setErrorMsg] = useState("");

  const handleFileSelect = useCallback(async (selectedFile: File) => {
    setFile(selectedFile);
    setStatus("loading");
    setErrorMsg("");

    try {
      const data = await convertFile(selectedFile);
      setResult(data);
      setStatus("done");
      toast.success("Convert thành công!");
    } catch (err: unknown) {
      setStatus("error");
      let message = "Đã xảy ra lỗi khi convert file.";

      if (err && typeof err === "object" && "response" in err) {
        const axiosErr = err as { response?: { data?: { detail?: string } } };
        message = axiosErr.response?.data?.detail ?? message;
      } else if (err instanceof Error) {
        message = err.message;
      }

      setErrorMsg(message);
      toast.error(message);
    }
  }, []);

  const handleReset = useCallback(() => {
    setFile(null);
    setResult(null);
    setStatus("idle");
    setErrorMsg("");
  }, []);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50/30">
      {/* Header */}
      <header className="border-b border-slate-200 bg-white/80 backdrop-blur-sm sticky top-0 z-10">
        <div className="max-w-5xl mx-auto px-4 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="flex items-center justify-center w-9 h-9 rounded-lg bg-blue-600 text-white">
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
            </div>
            <div>
              <h1 className="text-lg font-semibold text-slate-800 leading-tight">
                DOC → Markdown
              </h1>
              <p className="text-xs text-slate-400">Convert tài liệu sang Markdown tức thì</p>
            </div>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="max-w-5xl mx-auto px-4 py-8">
        {/* Upload section */}
        {status === "idle" && (
          <div className="max-w-xl mx-auto">
            <DropZone onFileSelect={handleFileSelect} />
          </div>
        )}

        {/* Loading */}
        {status === "loading" && file && (
          <div className="max-w-xl mx-auto space-y-4">
            <FileInfo fileName={file.name} fileSize={file.size} onRemove={() => {}} disabled />
            <LoadingState message="Đang upload và convert file..." />
          </div>
        )}

        {/* Error */}
        {status === "error" && file && (
          <div className="max-w-xl mx-auto space-y-4">
            <FileInfo fileName={file.name} fileSize={file.size} onRemove={handleReset} />
            <div className="rounded-xl border border-red-200 bg-red-50 p-5">
              <p className="text-sm font-medium text-red-700 mb-1">Convert thất bại</p>
              <p className="text-sm text-red-600">{errorMsg}</p>
            </div>
            <div className="flex justify-center">
              <button
                onClick={handleReset}
                className="text-sm font-medium text-blue-600 hover:text-blue-700 hover:underline"
              >
                Thử lại với file khác
              </button>
            </div>
          </div>
        )}

        {/* Result */}
        {status === "done" && result && (
          <div className="space-y-5">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
              {file && (
                <FileInfo fileName={file.name} fileSize={file.size} onRemove={handleReset} />
              )}
              <ActionBar
                markdown={result.markdown}
                filename={result.filename}
                onReset={handleReset}
              />
            </div>
            <MarkdownPreview markdown={result.markdown} />
          </div>
        )}
      </main>

      {/* Footer */}
      <footer className="border-t border-slate-200 bg-white/60 mt-auto">
        <div className="max-w-5xl mx-auto px-4 py-4 text-center text-xs text-slate-400">
          DOC-to-Markdown Converter · Built with React + FastAPI
        </div>
      </footer>
    </div>
  );
}
