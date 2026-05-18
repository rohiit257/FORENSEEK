"use client";

import { useCallback, useState } from "react";
import { useRouter } from "next/navigation";
import { Upload, FileSearch, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent } from "@/components/ui/card";
import { API_URL, cn } from "@/lib/utils";

const ACCEPT = "image/*,video/*,audio/*,.pdf,.docx";

export function UploadZone() {
  const router = useRouter();
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const upload = useCallback(
    async (file: File) => {
      setUploading(true);
      setError(null);
      const form = new FormData();
      form.append("file", file);

      try {
        const res = await fetch(`${API_URL}/api/upload`, { method: "POST", body: form });
        if (!res.ok) {
          const body = await res.json().catch(() => ({}));
          throw new Error(body.detail || "Upload failed");
        }
        const data = await res.json();
        router.push(`/report/${data.job_id}`);
      } catch (e) {
        setError(e instanceof Error ? e.message : "Upload failed");
      } finally {
        setUploading(false);
      }
    },
    [router]
  );

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setDragging(false);
      const file = e.dataTransfer.files[0];
      if (file) upload(file);
    },
    [upload]
  );

  return (
    <Card className="border-dashed border-primary/30 bg-card/60 backdrop-blur">
      <CardContent className="p-8">
        <div
          onDragOver={(e) => {
            e.preventDefault();
            setDragging(true);
          }}
          onDragLeave={() => setDragging(false)}
          onDrop={onDrop}
          className={cn(
            "flex flex-col items-center justify-center gap-4 rounded-lg border-2 border-dashed p-12 transition-colors",
            dragging ? "border-primary bg-primary/5" : "border-muted-foreground/25"
          )}
        >
          {uploading ? (
            <Loader2 className="h-12 w-12 animate-spin text-primary" />
          ) : (
            <Upload className="h-12 w-12 text-primary" />
          )}
          <div className="text-center">
            <p className="text-lg font-medium">Drop evidence file here</p>
            <p className="mt-1 text-sm text-muted-foreground">
              Images, video, audio, PDF, DOCX — analyzed with AI forensics
            </p>
          </div>
          <label>
            <input
              type="file"
              className="hidden"
              accept={ACCEPT}
              disabled={uploading}
              onChange={(e) => {
                const file = e.target.files?.[0];
                if (file) upload(file);
              }}
            />
            <Button asChild variant="secondary" disabled={uploading}>
              <span className="cursor-pointer">
                <FileSearch className="mr-2 h-4 w-4 inline" />
                Browse files
              </span>
            </Button>
          </label>
          {error && <p className="text-sm text-destructive">{error}</p>}
        </div>
      </CardContent>
    </Card>
  );
}
