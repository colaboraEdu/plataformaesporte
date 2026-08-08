import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatCurrency(value: number, currency = "BRL"): string {
  return new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency,
  }).format(value);
}

export function formatPercent(value: number, decimals = 1): string {
  return `${value >= 0 ? "+" : ""}${value.toFixed(decimals)}%`;
}

export function formatDate(date: string | Date): string {
  return new Intl.DateTimeFormat("pt-BR", {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
  }).format(new Date(date));
}

export function formatTime(date: string | Date): string {
  return new Intl.DateTimeFormat("pt-BR", {
    hour: "2-digit",
    minute: "2-digit",
  }).format(new Date(date));
}

export function formatDateTime(date: string | Date): string {
  return `${formatDate(date)} ${formatTime(date)}`;
}

export function getScoreColorClass(score: number): string {
  if (score >= 70) return "score-high";
  if (score >= 40) return "score-medium";
  return "score-low";
}

export function getEVColorClass(ev: number): string {
  if (ev > 0) return "ev-positive";
  return "ev-negative";
}

export function getRiskColor(level: string): string {
  switch (level) {
    case "low": return "text-emerald-600 bg-emerald-100 dark:text-emerald-400 dark:bg-emerald-900/50";
    case "moderate": return "text-amber-600 bg-amber-100 dark:text-amber-400 dark:bg-amber-900/50";
    case "high": return "text-orange-600 bg-orange-100 dark:text-orange-400 dark:bg-orange-900/50";
    case "very_high": return "text-red-600 bg-red-100 dark:text-red-400 dark:bg-red-900/50";
    default: return "text-muted-foreground bg-muted";
  }
}
