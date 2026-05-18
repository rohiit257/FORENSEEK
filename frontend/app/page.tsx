"use client";

import { Shield } from "lucide-react";
import { ConnectButton } from "@rainbow-me/rainbowkit";
import { UploadZone } from "@/components/UploadZone";

export default function HomePage() {
  return (
    <main className="mx-auto max-w-4xl px-4 py-16">
      <header className="mb-12 flex items-start justify-between gap-4">
        <div>
          <div className="mb-4 flex items-center gap-3">
            <Shield className="h-10 w-10 text-primary" />
            <h1 className="text-4xl font-bold tracking-tight">FORENSEEK</h1>
          </div>
          <p className="max-w-xl text-lg text-muted-foreground">
            Multimodal AI forensics platform. Upload digital evidence for metadata analysis,
            deepfake detection, steganography scanning, integrity verification, and
            blockchain-anchored reports.
          </p>
        </div>
        <ConnectButton />
      </header>

      <section className="mb-8 grid gap-4 sm:grid-cols-3 text-center text-sm">
        {[
          ["Metadata", "EXIF, GPS, timestamps"],
          ["AI Detection", "Deepfake & anomaly scoring"],
          ["Blockchain", "Polygon Amoy anchoring"],
        ].map(([title, desc]) => (
          <div key={title} className="rounded-lg border bg-card/50 p-4">
            <p className="font-medium text-primary">{title}</p>
            <p className="mt-1 text-muted-foreground">{desc}</p>
          </div>
        ))}
      </section>

      <UploadZone />
    </main>
  );
}
