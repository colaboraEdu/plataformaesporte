"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { TrendingUp, Plus, Play, Trash2, Power, PowerOff, BarChart3 } from "lucide-react";
import { API_BASE, getToken } from "@/lib/api";

const API = (endpoint: string, options: RequestInit = {}) =>
  fetch(`${API_BASE}/api/v1${endpoint}`, {
    ...options,
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${getToken()}`, ...options.headers },
  }).then((r) => r.json());

interface Strategy {
  id: string; name: string; description: string | null; is_active: boolean;
  total_entries: number; correct_entries: number; roi_pct: number | null; yield_pct: number | null;
  created_at: string;
}

export default function StrategiesPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState("");
  const [market, setMarket] = useState("1x2");
  const [minOdd, setMinOdd] = useState("1.30");
  const [maxOdd, setMaxOdd] = useState("3.00");
  const [minProb, setMinProb] = useState("50");
  const [minEv, setMinEv] = useState("0");
  const [backtestId, setBacktestId] = useState<string | null>(null);
  const [btResult, setBtResult] = useState<{results?: {total_entries?: number; wins?: number; hit_rate?: number; profit_loss?: number; roi_pct?: number; yield_pct?: number; max_drawdown_pct?: number; final_bankroll?: number}} | null>(null);

  const { data: strategies, isLoading } = useQuery<Strategy[]>({
    queryKey: ["strategies"],
    queryFn: () => API("/strategies"),
  });

  const createMutation = useMutation({
    mutationFn: () =>
      API(`/strategies?name=${encodeURIComponent(name)}&market=${market}&min_odd=${minOdd}&max_odd=${maxOdd}&min_probability=${minProb}&min_ev=${minEv}`,
        { method: "POST" }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["strategies"] }); setShowForm(false); setName(""); },
  });

  const toggleMutation = useMutation({
    mutationFn: ({ id, active }: { id: string; active: boolean }) =>
      API(`/strategies/${id}/toggle?active=${active}`, { method: "PUT" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["strategies"] }),
  });

  const deleteMutation = useMutation({
    mutationFn: (id: string) => API(`/strategies/${id}`, { method: "DELETE" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["strategies"] }),
  });

  const runBacktest = async (strategyId: string) => {
    setBacktestId(strategyId);
    setBtResult(null);
    const result = await API(
      `/strategies/${strategyId}/backtest?start_date=2025-01-01&end_date=2025-12-31&initial_bankroll=1000&stake_type=fixed&stake_value=10`,
      { method: "POST" }
    );
    setBtResult(result);
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2"><TrendingUp className="h-6 w-6 text-primary" />Estratégias</h1>
          <p className="text-muted-foreground">Crie e gerencie suas estratégias de análise</p>
        </div>
        <Button onClick={() => setShowForm(!showForm)}>
          <Plus className="h-4 w-4" /> Nova Estratégia
        </Button>
      </div>

      {showForm && (
        <Card>
          <CardHeader><CardTitle>Nova Estratégia</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <Input placeholder="Nome da estratégia" value={name} onChange={(e) => setName(e.target.value)} />
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
              <div><label className="text-xs">Mercado</label><select className="w-full rounded-lg border p-2 text-sm" value={market} onChange={(e) => setMarket(e.target.value)}><option value="1x2">1X2</option><option value="over-under-25">Over 2.5</option><option value="both-to-score">BTTS</option></select></div>
              <div><label className="text-xs">Odd Mín</label><Input type="number" step="0.01" value={minOdd} onChange={(e) => setMinOdd(e.target.value)} /></div>
              <div><label className="text-xs">Odd Máx</label><Input type="number" step="0.01" value={maxOdd} onChange={(e) => setMaxOdd(e.target.value)} /></div>
              <div><label className="text-xs">Prob Mín %</label><Input type="number" value={minProb} onChange={(e) => setMinProb(e.target.value)} /></div>
              <div><label className="text-xs">EV Mín %</label><Input type="number" value={minEv} onChange={(e) => setMinEv(e.target.value)} /></div>
            </div>
            <Button onClick={() => createMutation.mutate()} loading={createMutation.isPending}>Criar Estratégia</Button>
          </CardContent>
        </Card>
      )}

      {isLoading ? (
        <div className="space-y-3">{[...Array(3)].map((_, i) => <Skeleton key={i} className="h-24" />)}</div>
      ) : (
        <div className="space-y-3">
          {strategies?.map((s) => (
            <Card key={s.id}>
              <CardContent className="flex items-center gap-4 py-4">
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <h3 className="font-semibold">{s.name}</h3>
                    <Badge variant={s.is_active ? "success" : "secondary"}>{s.is_active ? "Ativa" : "Pausada"}</Badge>
                  </div>
                  <div className="flex gap-4 mt-1 text-sm text-muted-foreground">
                    <span>{s.total_entries} entradas</span>
                    {s.roi_pct != null && <span className={s.roi_pct >= 0 ? "text-emerald-600" : "text-red-600"}>ROI: {s.roi_pct >= 0 ? "+" : ""}{s.roi_pct.toFixed(1)}%</span>}
                  </div>
                </div>
                <div className="flex items-center gap-1">
                  <Button variant="ghost" size="icon" onClick={() => toggleMutation.mutate({ id: s.id, active: !s.is_active })} title={s.is_active ? "Pausar" : "Ativar"}>
                    {s.is_active ? <PowerOff className="h-4 w-4" /> : <Power className="h-4 w-4" />}
                  </Button>
                  <Button variant="ghost" size="icon" onClick={() => runBacktest(s.id)} title="Backtest">
                    <Play className="h-4 w-4" />
                  </Button>
                  <Button variant="ghost" size="icon" onClick={() => deleteMutation.mutate(s.id)} title="Excluir">
                    <Trash2 className="h-4 w-4 text-destructive" />
                  </Button>
                </div>
              </CardContent>
            </Card>
          ))}
          {!strategies?.length && <Card><CardContent className="py-8 text-center text-muted-foreground">Nenhuma estratégia criada</CardContent></Card>}
        </div>
      )}

      {btResult && (
        <Card className="border-primary/50">
          <CardHeader><CardTitle className="flex items-center gap-2"><BarChart3 className="h-5 w-5 text-primary" />Resultado do Backtest</CardTitle></CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
              {[
                ["Entradas", btResult.results?.total_entries ?? "-"],
                ["Acertos", btResult.results?.wins ?? "-"],
                ["Hit Rate", `${btResult.results?.hit_rate ?? "-"}%`],
                ["Lucro", `R$ ${btResult.results?.profit_loss ?? "-"}`],
                ["ROI", `${btResult.results?.roi_pct ?? "-"}%`],
                ["Yield", `${btResult.results?.yield_pct ?? "-"}%`],
                ["Drawdown Máx", `${btResult.results?.max_drawdown_pct ?? "-"}%`],
                ["Banca Final", `R$ ${btResult.results?.final_bankroll ?? "-"}`],
              ].map(([label, value]) => (
                <div key={label} className="text-center p-3 rounded-lg bg-secondary/50">
                  <p className="text-xs text-muted-foreground">{label}</p>
                  <p className="text-xl font-bold">{value}</p>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
