"use client";

import { useEffect, useState } from "react";
import { Progress } from "@/components/ui/progress";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { WS_URL } from "@/lib/utils";

const STAGES = [
  { key: "metadata", label: "Metadata extraction", percent: 10 },
  { key: "deepfake", label: "AI detection model", percent: 25 },
  { key: "steganography", label: "Steganography scan", percent: 45 },
  { key: "integrity", label: "Integrity checks", percent: 65 },
  { key: "narrative", label: "AI narrative generation", percent: 80 },
  { key: "finalized", label: "Report finalized", percent: 100 },
];

interface ProgressTrackerProps {
  jobId: string;
  onComplete?: () => void;
}

export function ProgressTracker({ jobId, onComplete }: ProgressTrackerProps) {
  const [percent, setPercent] = useState(0);
  const [stage, setStage] = useState("queued");
  const [message, setMessage] = useState("Waiting to start analysis...");

  useEffect(() => {
    const ws = new WebSocket(`${WS_URL}/ws/${jobId}`);

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === "ping") return;
      if (data.type === "complete") {
        setPercent(100);
        setStage("finalized");
        setMessage("Report ready");
        onComplete?.();
        ws.close();
        return;
      }
      if (data.type === "error") {
        setMessage(data.message || "Analysis failed");
        return;
      }
      if (data.percent !== undefined) {
        setPercent(data.percent);
        setStage(data.stage || stage);
        setMessage(data.message || "");
        if (data.percent >= 100) onComplete?.();
      }
    };

    ws.onerror = () => setMessage("Connection lost — polling fallback active");

    return () => ws.close();
  }, [jobId, onComplete, stage]);

  const currentIdx = STAGES.findIndex((s) => s.key === stage);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-lg">Analysis Progress</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        <Progress value={percent} />
        <p className="text-sm text-muted-foreground">{message}</p>
        <ul className="space-y-2 text-sm">
          {STAGES.map((s, i) => (
            <li
              key={s.key}
              className={
                i <= currentIdx ? "text-primary font-medium" : "text-muted-foreground"
              }
            >
              {s.percent}% — {s.label}
              {i === currentIdx && " …"}
            </li>
          ))}
        </ul>
      </CardContent>
    </Card>
  );
}
