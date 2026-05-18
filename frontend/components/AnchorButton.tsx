"use client";

import { useEffect, useState } from "react";
import { ConnectButton } from "@rainbow-me/rainbowkit";
import { useAccount, useWriteContract, useWaitForTransactionReceipt } from "wagmi";
import { keccak256, toBytes } from "viem";
import { Button } from "@/components/ui/button";
import { Link2, Loader2 } from "lucide-react";
import { FORENSIC_ANCHOR_ABI, FORENSIC_ANCHOR_ADDRESS } from "@/lib/wagmi";
import { API_URL } from "@/lib/utils";

interface AnchorButtonProps {
  jobId: string;
  fileHash: string;
}

export function AnchorButton({ jobId, fileHash }: AnchorButtonProps) {
  const { isConnected } = useAccount();
  const [txRecorded, setTxRecorded] = useState<string | null>(null);
  const { writeContract, data: hash, isPending, error } = useWriteContract();
  const { isLoading: confirming, isSuccess } = useWaitForTransactionReceipt({ hash });

  useEffect(() => {
    if (isSuccess && hash && !txRecorded) {
      fetch(`${API_URL}/api/report/${jobId}/anchor`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tx_hash: hash }),
      }).then(() => setTxRecorded(hash));
    }
  }, [isSuccess, hash, jobId, txRecorded]);

  const anchor = () => {
    const reportHash = keccak256(toBytes(fileHash + jobId));
    writeContract({
      address: FORENSIC_ANCHOR_ADDRESS,
      abi: FORENSIC_ANCHOR_ABI,
      functionName: "anchorReport",
      args: [reportHash, jobId],
    });
  };

  if (!isConnected) {
    return <ConnectButton />;
  }

  return (
    <div className="flex flex-col gap-2">
      <Button onClick={anchor} disabled={isPending || confirming || !!txRecorded}>
        {isPending || confirming ? (
          <Loader2 className="mr-2 h-4 w-4 animate-spin" />
        ) : (
          <Link2 className="mr-2 h-4 w-4" />
        )}
        {txRecorded ? "Anchored on Polygon Amoy" : "Anchor to Blockchain"}
      </Button>
      {txRecorded && (
        <p className="text-xs text-muted-foreground break-all">Tx: {txRecorded}</p>
      )}
      {error && <p className="text-xs text-destructive">{error.message}</p>}
    </div>
  );
}
