import { useRef, useState } from "react";
import { FileUp, UploadCloud } from "lucide-react";

import { cn } from "@/lib/utils";

interface FileDropzoneProps {
  onFileSelect: (file: File) => void;
  accept?: string;
  selectedFilename?: string | null;
}

export function FileDropzone({
  onFileSelect,
  accept = ".pdf,.png,.jpg,.jpeg",
  selectedFilename,
}: FileDropzoneProps) {
  const inputRef = useRef<HTMLInputElement | null>(null);
  const [dragging, setDragging] = useState(false);

  const handleFiles = (files: FileList | null) => {
    if (files && files[0]) {
      onFileSelect(files[0]);
    }
  };

  return (
    <div
      onDragOver={(e) => {
        e.preventDefault();
        setDragging(true);
      }}
      onDragLeave={() => setDragging(false)}
      onDrop={(e) => {
        e.preventDefault();
        setDragging(false);
        handleFiles(e.dataTransfer.files);
      }}
      onClick={() => inputRef.current?.click()}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          inputRef.current?.click();
        }
      }}
      role="button"
      tabIndex={0}
      aria-label="Upload lab report file"
      className={cn(
        "flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed p-8 text-center transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring",
        dragging
          ? "border-primary bg-accent/60"
          : "border-border bg-muted/40 hover:border-primary/60 hover:bg-muted/70"
      )}
    >
      <input
        ref={inputRef}
        type="file"
        accept={accept}
        className="hidden"
        onChange={(e) => handleFiles(e.target.files)}
      />
      <div className="flex h-12 w-12 items-center justify-center rounded-2xl bg-accent text-accent-foreground">
        {selectedFilename ? (
          <FileUp className="h-6 w-6" aria-hidden="true" />
        ) : (
          <UploadCloud className="h-6 w-6" aria-hidden="true" />
        )}
      </div>
      <p className="mt-3 text-sm font-semibold">
        {selectedFilename
          ? `Selected: ${selectedFilename}`
          : "Drop your lab report PDF or photo here"}
      </p>
      <p className="mt-1 text-xs text-muted-foreground">
        Supports PDF, PNG, JPG up to 10 MB. Your uploaded file is deleted right after OCR.
      </p>
    </div>
  );
}
