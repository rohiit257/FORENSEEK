"use client";

import { getDefaultConfig } from "@rainbow-me/rainbowkit";
import { polygonAmoy } from "viem/chains";

export const config = getDefaultConfig({
  appName: "FORENSEEK",
  projectId: process.env.NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID || "YOUR_WALLETCONNECT_PROJECT_ID",
  chains: [polygonAmoy],
  ssr: true,
});

export const FORENSIC_ANCHOR_ABI = [
  {
    inputs: [
      { name: "reportHash", type: "bytes32" },
      { name: "jobId", type: "string" },
    ],
    name: "anchorReport",
    outputs: [{ name: "", type: "uint256" }],
    stateMutability: "nonpayable",
    type: "function",
  },
  {
    inputs: [{ name: "anchorId", type: "uint256" }],
    name: "getAnchor",
    outputs: [
      { name: "reportHash", type: "bytes32" },
      { name: "jobId", type: "string" },
      { name: "anchoredBy", type: "address" },
      { name: "timestamp", type: "uint256" },
    ],
    stateMutability: "view",
    type: "function",
  },
  {
    anonymous: false,
    inputs: [
      { indexed: true, name: "anchorId", type: "uint256" },
      { indexed: true, name: "anchoredBy", type: "address" },
      { indexed: false, name: "reportHash", type: "bytes32" },
      { indexed: false, name: "jobId", type: "string" },
    ],
    name: "ReportAnchored",
    type: "event",
  },
] as const;

export const FORENSIC_ANCHOR_ADDRESS = (process.env.NEXT_PUBLIC_ANCHOR_CONTRACT_ADDRESS ||
  "0x0000000000000000000000000000000000000000") as `0x${string}`;
