"use client";

import { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, Download } from "lucide-react";
import { ConnectButton } from "@rainbow-me/rainbowkit";
import { ProgressTracker } from "@/components/ProgressTracker";
import { ScoreGauge } from "@/components/ScoreGauge";
import { ReportCard } from "@/components/ReportCard";
import { AnchorButton } from "@/components/AnchorButton";
import { Button } from "@/components/ui/button";
import { API_URL } from "@/lib/utils";

interface ForensicReport {
  job_id: string;
  filename: string;
  file_type: string;
  status: string;
  overall_risk_score: number;
  file_hash_sha256: string;
  metadata?: { raw?: Record<string, unknown>; anomalies?: Array<{ code: string; severity: string; description: string }> };
  deepfake?: { label: string; confidence: number; applicable: boolean };
  steganography?: { suspicious: boolean; details: string };
  integrity?: { mime_mismatch: boolean; notes: string[] };
  narrative?: {
    executive_summary: string;
    technical_findings: string;
    risk_assessment: string;
    recommendations: string[];
  };
  blockchain_tx_hash?: string;
}

export default function ReportPage({ params }: { params: { id: string } }) {
  const jobId = params.id;
  const [report, setReport] = useState<ForensicReport | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchReport = useCallback(async () => {
    try {
      const res = await fetch(`${API_URL}/api/report/${jobId}`);
      if (res.status === 202) {
        setReport(null);
        return;
      }
      if (!res.ok) throw new Error("Report not found");
      const data = await res.json();
      setReport(data.report);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Failed to load report");
    } finally {
      setLoading(false);
    }
  }, [jobId]);

  useEffect(() => {
    fetchReport();
    const interval = setInterval(() => {
      if (!report) fetchReport();
    }, 3000);
    return () => clearInterval(interval);
  }, [fetchReport, report]);

  const isComplete = report?.status === "completed";

  return (
    <main className="mx-auto max-w-5xl px-4 py-10">
      <header className="mb-8 flex items-center justify-between">
        <Link href="/" className="flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground">
          <ArrowLeft className="h-4 w-4" />
          New analysis
        </Link>
        <ConnectButton />
      </header>

      <h1 className="mb-2 text-2xl font-bold">Forensic Report</h1>
      <p className="mb-6 font-mono text-sm text-muted-foreground">{jobId}</p>

      {!isComplete && (
        <ProgressTracker jobId={jobId} onComplete={fetchReport} />
      )}

      {loading && !report && !error && (
        <p className="mt-8 text-muted-foreground">Loading report...</p>
      )}

      {error && <p className="text-destructive">{error}</p>}

      {report && (
        <div className="mt-8 space-y-6">
          <div className="flex flex-col gap-6 md:flex-row md:items-center md:justify-between">
            <div>
              <h2 className="text-xl font-semibold">{report.filename}</h2>
              <p className="text-sm text-muted-foreground capitalize">{report.file_type}</p>
              <p className="mt-2 font-mono text-xs break-all">{report.file_hash_sha256}</p>
            </div>
            <div className="relative flex items-center justify-center">
              <ScoreGauge score={report.overall_risk_score} />
            </div>
          </div>

          {report.narrative && (
            <ReportCard title="Executive Summary">
              <p className="text-foreground">{report.narrative.executive_summary}</p>
            </ReportCard>
          )}

          {report.deepfake?.applicable && (
            <ReportCard
              title="Deepfake Detection"
              variant={report.deepfake.label === "fake" ? "danger" : "default"}
            >
              <p>
                Result: <strong>{report.deepfake.label}</strong> (
                {(report.deepfake.confidence * 100).toFixed(1)}% confidence)
              </p>
            </ReportCard>
          )}

          {report.metadata?.anomalies && report.metadata.anomalies.length > 0 && (
            <ReportCard title="Metadata Anomalies" variant="warning">
              <ul className="list-disc pl-4 space-y-1">
                {report.metadata.anomalies.map((a) => (
                  <li key={a.code}>
                    [{a.severity}] {a.description}
                  </li>
                ))}
              </ul>
            </ReportCard>
          )}

          {report.steganography && (
            <ReportCard
              title="Steganography"
              variant={report.steganography.suspicious ? "warning" : "default"}
            >
              <p>{report.steganography.details}</p>
            </ReportCard>
          )}

          {report.narrative && (
            <>
              <ReportCard title="Technical Findings">
                <pre className="whitespace-pre-wrap text-xs">{report.narrative.technical_findings}</pre>
              </ReportCard>
              <ReportCard title="Risk Assessment">
                <p>{report.narrative.risk_assessment}</p>
              </ReportCard>
              <ReportCard title="Recommendations">
                <ul className="list-disc pl-4 space-y-1">
                  {report.narrative.recommendations?.map((r, i) => (
                    <li key={i}>{r}</li>
                  ))}
                </ul>
              </ReportCard>
            </>
          )}

          <div className="flex flex-wrap gap-4 pt-4 border-t">
            <AnchorButton jobId={jobId} fileHash={report.file_hash_sha256} />
            <Button variant="outline" asChild>
              <a href={`${API_URL}/api/report/${jobId}/pdf`} download>
                <Download className="mr-2 h-4 w-4" />
                Export PDF
              </a>
            </Button>
          </div>

          {report.blockchain_tx_hash && (
            <p className="text-xs text-muted-foreground break-all">
              Anchored: {report.blockchain_tx_hash}
            </p>
          )}
        </div>
      )}
    </main>
  );
}
