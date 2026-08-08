"use client";

import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Brain, Activity, TrendingUp } from "lucide-react";
import { API_BASE, getToken } from "@/lib/api";

const API = (e: string) => fetch(`${API_BASE}/api/v1${e}`, { headers: { Authorization: `Bearer ${getToken()}` } }).then(r => r.json());

export default function ModelMonitoringPage() {
  const { data: models } = useQuery({ queryKey: ["admin-models"], queryFn: () => API("/admin/models") });
  const { data: drift } = useQuery({ queryKey: ["model-drift"], queryFn: () => API("/pipeline/model-drift") });
  const { data: quality } = useQuery({ queryKey: ["data-quality"], queryFn: () => API("/pipeline/data-quality") });
  const { data: anomalies } = useQuery({ queryKey: ["anomalies"], queryFn: () => API("/pipeline/anomalies") });

  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><Brain className="h-6 w-6 text-primary" />Monitoramento de Modelos</h1><p className="text-muted-foreground">MLOps — performance, drift e qualidade dos dados</p></div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {[["Modelos Ativos", models?.length || 0], ["Drift Detectado", drift?.drift_checks?.filter((d: Record<string,unknown>) => d.drift_detected).length || 0], ["Qualidade Dados", quality?.is_fresh ? "Fresh" : "Stale"], ["Anomalias", anomalies?.total || 0]].map(([l, v]) => (
          <Card key={l as string}><CardContent className="pt-6 text-center"><p className="text-2xl font-bold">{v}</p><p className="text-xs text-muted-foreground">{l as string}</p></CardContent></Card>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card><CardHeader><CardTitle className="flex items-center gap-2"><Activity className="h-4 w-4" />Versões dos Modelos</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            {(models || []).map((m: Record<string,unknown>) => (
              <div key={m.id as string} className="flex items-center justify-between p-3 rounded-lg border">
                <div><p className="font-medium text-sm">{m.name as string}</p><p className="text-xs text-muted-foreground">{m.type as string} • {m.target_market as string || "multi"}</p></div>
                <Badge variant={m.is_active ? "success" : "secondary"}>{m.is_active ? "Ativo" : "Inativo"}</Badge>
              </div>
            ))}
          </CardContent></Card>

        <Card><CardHeader><CardTitle className="flex items-center gap-2"><TrendingUp className="h-4 w-4" />Drift dos Modelos</CardTitle></CardHeader>
          <CardContent className="space-y-3">
            {(drift?.drift_checks || []).map((d: Record<string,unknown>, i: number) => (
              <div key={i} className="flex items-center justify-between p-3 rounded-lg border">
                <div><p className="font-medium text-sm">v{d.version as string}</p><p className="text-xs text-muted-foreground">Accuracy: {(d.recent_accuracy as number * 100).toFixed(1)}% (treino: {(d.training_accuracy as number * 100).toFixed(1)}%)</p></div>
                <Badge variant={d.drift_detected ? "destructive" : "success"}>{d.drift_detected ? "Drift" : "Estável"}</Badge>
              </div>
            ))}
          </CardContent></Card>
      </div>

      <Card><CardHeader><CardTitle>Qualidade dos Dados</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            {[["Partidas", quality?.matches_total], ["Odds", quality?.odds_total], ["Odds/Partida", quality?.odds_per_match], ["Freshness", `${quality?.data_freshness_minutes || "—"} min`]].map(([l, v]) => (
              <div key={l as string} className="text-center p-3 rounded-lg bg-secondary/50"><p className="text-lg font-bold">{v}</p><p className="text-xs text-muted-foreground">{l as string}</p></div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
