"use client";

import { useQuery } from "@tanstack/react-query";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { History, TrendingUp, TrendingDown, Minus } from "lucide-react";
import { API_BASE, getToken } from "@/lib/api";

const API = (e: string) => fetch(`${API_BASE}/api/v1${e}`, { headers: { Authorization: `Bearer ${getToken()}` } }).then(r => r.json());

export default function HistoryPage() {
  const { data, isLoading } = useQuery({ queryKey: ["history"], queryFn: () => API("/strategies/history/predictions?limit=50") });

  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><History className="h-6 w-6 text-primary" />Histórico</h1><p className="text-muted-foreground">Previsões e análises realizadas</p></div>

      {isLoading ? [...Array(8)].map((_, i) => <Skeleton key={i} className="h-16" />) :
        <div className="space-y-2">
          {(data || []).map((h: Record<string,unknown>, i: number) => (
            <Card key={i}><CardContent className="flex items-center gap-4 py-3">
              <div className="flex-1"><p className="font-medium text-sm">Match #{String(h.match_id).slice(0,8)}</p><p className="text-xs text-muted-foreground">{h.generated_at ? new Date(h.generated_at as string).toLocaleString("pt-BR") : "—"}</p></div>
              <Badge variant="secondary" className="text-xs">Score: {h.betvision_score as number}</Badge>
              <Badge variant={h.was_correct ? "success" : h.was_correct === false ? "destructive" : "outline"} className="text-xs">
                {h.was_correct === true ? "✅" : h.was_correct === false ? "❌" : "—"} {(h.match_status as string) || "pending"}
              </Badge>
            </CardContent></Card>
          ))}
          {!data?.length && <Card><CardContent className="py-8 text-center text-muted-foreground">Nenhum histórico disponível</CardContent></Card>}
        </div>
      }
    </div>
  );
}
