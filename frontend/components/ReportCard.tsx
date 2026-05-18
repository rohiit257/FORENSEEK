"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AlertTriangle, Shield, FileText } from "lucide-react";

interface ReportCardProps {
  title: string;
  children: React.ReactNode;
  variant?: "default" | "warning" | "danger";
}

export function ReportCard({ title, children, variant = "default" }: ReportCardProps) {
  const icons = {
    default: FileText,
    warning: AlertTriangle,
    danger: Shield,
  };
  const Icon = icons[variant];
  const borders = {
    default: "border-border",
    warning: "border-amber-500/40",
    danger: "border-red-500/40",
  };

  return (
    <Card className={borders[variant]}>
      <CardHeader className="flex flex-row items-center gap-2 pb-2">
        <Icon className="h-5 w-5 text-primary" />
        <CardTitle className="text-base">{title}</CardTitle>
      </CardHeader>
      <CardContent className="text-sm text-muted-foreground prose-invert max-w-none">
        {children}
      </CardContent>
    </Card>
  );
}
