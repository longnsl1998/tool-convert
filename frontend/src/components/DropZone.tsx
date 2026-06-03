import { useCallback, useRef, useState } from "react";
import { Upload, FileText } from "lucide-react";
import { cn, isSupportedFile } from "../lib/utils";

interface DropZoneProps {
  onFileSelect: (file: File) => void;
  disabled?: boolean;
}

export default function DropZone({ onFileSelect, disabled }: DropZoneProps) {
  const [isDragOver, setIsDragOver] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragOver(false);
      if (disabled) return;

      const file = e.dataTransfer.files[0];
      if (file && isSupportedFile(file)) {
        onFileSelect(file);
      }
    },
    [disabled, onFileSelect]
  );

  const handleDragOver = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      if (!disabled) setIsDragOver(true);
    },
    [disabled]
  );

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragOver(false);
  }, []);

  const handleInputChange = useCallback(
    (e: React.ChangeEvent<HTMLInputElement>) => {
      const file = e.target.files?.[0];
      if (file) onFileSelect(file);
      // Reset để có thể chọn lại cùng 1 file
      e.target.value = "";
    },
    [onFileSelect]
  );

  return (
    <div
      onDrop={handleDrop}
      onDragOver={handleDragOver}
      onDragLeave={handleDragLeave}
      onClick={() => !disabled && inputRef.current?.click()}
      className={cn(
        "relative flex flex-col items-center justify-center gap-4 rounded-2xl border-2 border-dashed p-12 transition-all duration-200 cursor-pointer",
        "hover:border-blue-400 hover:bg-blue-50/50",
        isDragOver && "border-blue-500 bg-blue-50 scale-[1.02] shadow-lg",
        !isDragOver && "border-slate-300 bg-white",
        disabled && "opacity-50 cursor-not-allowed hover:border-slate-300 hover:bg-white"
      )}
    >
      <input
        ref={inputRef}
        type="file"
        accept=".doc,.docx,.pdf"
        onChange={handleInputChange}
        className="hidden"
        disabled={disabled}
      />

      <div
        className={cn(
          "flex items-center justify-center w-16 h-16 rounded-full transition-colors",
          isDragOver ? "bg-blue-100 text-blue-600" : "bg-slate-100 text-slate-400"
        )}
      >
        {isDragOver ? (
          <FileText className="w-8 h-8" />
        ) : (
          <Upload className="w-8 h-8" />
        )}
      </div>

      <div className="text-center">
        <p className="text-base font-medium text-slate-700">
          {isDragOver ? "Thả file vào đây" : "Kéo thả file hoặc nhấn để chọn"}
        </p>
        <p className="mt-1 text-sm text-slate-400">
          Hỗ trợ .doc, .docx, .pdf — Tối đa 10MB
        </p>
      </div>
    </div>
  );
}
