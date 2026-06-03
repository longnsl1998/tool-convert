import { FileText, X } from "lucide-react";
import { formatFileSize } from "../lib/utils";

interface FileInfoProps {
  fileName: string;
  fileSize: number;
  onRemove: () => void;
  disabled?: boolean;
}

export default function FileInfo({ fileName, fileSize, onRemove, disabled }: FileInfoProps) {
  const ext = fileName.split(".").pop()?.toUpperCase() ?? "";

  return (
    <div className="flex items-center gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-sm">
      {/* Icon */}
      <div className="flex items-center justify-center w-10 h-10 rounded-lg bg-blue-50 text-blue-600 shrink-0">
        <FileText className="w-5 h-5" />
      </div>

      {/* Info */}
      <div className="flex-1 min-w-0">
        <p className="text-sm font-medium text-slate-800 truncate">{fileName}</p>
        <p className="text-xs text-slate-400 mt-0.5">
          {ext} · {formatFileSize(fileSize)}
        </p>
      </div>

      {/* Remove button */}
      {!disabled && (
        <button
          onClick={(e) => {
            e.stopPropagation();
            onRemove();
          }}
          className="flex items-center justify-center w-8 h-8 rounded-lg text-slate-400 hover:text-red-500 hover:bg-red-50 transition-colors"
          title="Xóa file"
        >
          <X className="w-4 h-4" />
        </button>
      )}
    </div>
  );
}
