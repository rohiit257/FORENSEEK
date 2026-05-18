import { NextRequest, NextResponse } from "next/server";

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

/** Proxy blockchain anchor tx hash to backend after client-side contract call */
export async function POST(
  request: NextRequest,
  { params }: { params: { id?: string } }
) {
  const body = await request.json();
  const jobId = body.job_id || params?.id;
  const txHash = body.tx_hash;

  if (!jobId || !txHash) {
    return NextResponse.json({ error: "job_id and tx_hash required" }, { status: 400 });
  }

  const res = await fetch(`${API_URL}/api/report/${jobId}/anchor`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ tx_hash: txHash }),
  });

  const data = await res.json().catch(() => ({}));
  return NextResponse.json(data, { status: res.status });
}
