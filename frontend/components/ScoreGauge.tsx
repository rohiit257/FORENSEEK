"use client";

import { cn } from "@/lib/utils";

interface ScoreGaugeProps {
  score: number;
  className?: string;
}

export function ScoreGauge({ score, className }: ScoreGaugeProps) {
  const clamped = Math.min(100, Math.max(0, score));
  const level = clamped < 35 ? "low" : clamped < 65 ? "medium" : "high";
  const colors = {
    low: "text-emerald-400",
    medium: "text-amber-400",
    high: "text-red-400",
  };
  const strokeColors = {
    low: "#34d399",
    medium: "#fbbf24",
    high: "#f87171",
  };

  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (clamped / 100) * circumference;

  return (
    <div className={cn("relative flex flex-col items-center", className)}>
      <svg width="140" height="140" className="-rotate-90">
        <circle
          cx="70"
          cy="70"
          r={radius}
          fill="none"
          stroke="hsl(var(--secondary))"
          strokeWidth="10"
        />
        <circle
          cx="70"
          cy="70"
          r={radius}
          fill="none"
          stroke={strokeColors[level]}
          strokeWidth="10"
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          className="transition-all duration-700"
        />
      </svg>
      <div className="absolute flex flex-col items-center justify-center" style={{ width: 140, height: 140 }}>
        <span className={cn("text-3xl font-bold", colors[level])}>{clamped.toFixed(0)}</span>
        <span className="text-xs text-muted-foreground uppercase tracking-wider">Risk</span>
      </div>
    </div>
  );
}
