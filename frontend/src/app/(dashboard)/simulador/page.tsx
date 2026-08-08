"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Dices, Play, TrendingUp } from "lucide-react";
import { catalogApi, type MatchItem } from "@/lib/api";
import { API_BASE, getToken } from "@/lib/api";

const API = (e: string, o: RequestInit = {}) =>
  fetch(`${API_BASE}/api/v1${e}`, { ...o, headers: { "Content-Type": "application/json", Authorization: `Bearer ${getToken()}`, ...o.headers } }).then(r => r.json());

export default function SimuladorPage() {
  const [selectedMatch, setSelectedMatch] = useState<string>("");
  const [simulations, setSimulations] = useState(10000);
  const [result, setResult] = useState<Record<string,unknown> | null>(null);
  const [loading, setLoading] = useState(false);

  const { data: matches } = useQuery({
    queryKey: ["matches-sim"],
    queryFn: () => catalogApi.getMatches({ page_size: "20" }),
  });

  const runSimulation = async () => {
    if (!selectedMatch) return;
    setLoading(true);
    const data = await API(`/premium/monte-carlo/${selectedMatch}?simulations=${simulations}`, { method: "POST" });
    setResult(data);
    setLoading(false);
  };

  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><Dices className="h-6 w-6 text-primary" />Simulador Monte Carlo</h1><p className="text-muted-foreground">Execute milhares de simulações para estimar probabilidades</p></div>

      <Card>
        <CardHeader><CardTitle>Configuração</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          <div><label className="text-sm font-medium">Partida</label>
            <select className="w-full rounded-lg border p-2 mt-1" value={selectedMatch} onChange={e => setSelectedMatch(e.target.value)}>
              <option value="">Selecione uma partida...</option>
              {matches?.items?.map((m: MatchItem) => (
                <option key={m.id} value={m.id}>{m.home_team.name} vs {m.away_team.name}</option>
              ))}
            </select>
          </div>
          <div><label className="text-sm font-medium">Número de Simulações</label>
            <div className="flex gap-2 mt-1">
              {[10000, 50000, 100000].map(n => (
                <Button key={n} variant={simulations === n ? "default" : "outline"} size="sm" onClick={() => setSimulations(n)}>{n.toLocaleString()}</Button>
              ))}
            </div>
          </div>
          <Button onClick={runSimulation} loading={loading} disabled={!selectedMatch}><Play className="h-4 w-4" /> Executar Simulação</Button>
        </CardContent>
      </Card>

      {result && (
        <div className="space-y-6">
          <Card>
            <CardHeader><CardTitle>Resultados — {(result.home_team as string)} vs {result.away_team as string}</CardTitle></CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-4">
                {[
                  ["Casa", `${((result.probabilities as {home_win:number})?.home_win * 100).toFixed(1)}%`],
                  ["Empate", `${((result.probabilities as {draw:number})?.draw * 100).toFixed(1)}%`],
                  ["Fora", `${((result.probabilities as {away_win:number})?.away_win * 100).toFixed(1)}%`],
                  ["Gols Casa", (result.expected_goals as {home:number})?.home],
                  ["Gols Fora", (result.expected_goals as {away:number})?.away],
                ].map(([label, value]) => (
                  <div key={label as string} className="text-center p-4 rounded-xl bg-secondary/50">
                    <p className="text-xs text-muted-foreground">{label}</p>
                    <p className="text-2xl font-bold mt-1">{value}</p>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <Card>
              <CardHeader><CardTitle>Placares Mais Prováveis</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-2">
                  {(result.top_scorelines as Array<{home:number;away:number;pct:number}>)?.slice(0, 8).map((s, i) => (
                    <div key={i} className="flex items-center justify-between"><span className="font-mono">{s.home} - {s.away}</span><div className="flex-1 mx-3 h-2 bg-secondary rounded-full overflow-hidden"><div className="h-full bg-primary rounded-full" style={{width: `${Math.min(s.pct * 3, 100)}%`}} /></div><span className="text-sm text-muted-foreground w-12 text-right">{s.pct}%</span></div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader><CardTitle>Over/Under & BTTS</CardTitle></CardHeader>
              <CardContent>
                <div className="space-y-3">
                  {[
                    ["Over 0.5", (result.over_under as {over_05:number})?.over_05],
                    ["Over 1.5", (result.over_under as {over_15:number})?.over_15],
                    ["Over 2.5", (result.over_under as {over_25:number})?.over_25],
                    ["Over 3.5", (result.over_under as {over_35:number})?.over_35],
                    ["BTTS Sim", (result.both_to_score as {yes:number})?.yes],
                    ["BTTS Não", (result.both_to_score as {no:number})?.no],
                  ].map(([label, value]) => (
                    <div key={label as string} className="flex items-center justify-between"><span className="text-sm">{label}</span><div className="flex-1 mx-3 h-2 bg-secondary rounded-full overflow-hidden"><div className="h-full bg-emerald-500 rounded-full" style={{width: `${(value as number) * 100}%`}} /></div><span className="text-sm font-mono w-14 text-right">{((value as number) * 100).toFixed(0)}%</span></div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader><CardTitle>Distribuição de Gols</CardTitle></CardHeader>
            <CardContent>
              <div className="flex items-end gap-1 h-32">
                {Object.entries(result.goal_distribution as Record<string,number> || {}).map(([goals, pct]) => (
                  <div key={goals} className="flex-1 flex flex-col items-center">
                    <span className="text-[10px] mb-1">{pct}%</span>
                    <div className="w-full bg-primary/80 rounded-t" style={{height: `${Math.min(pct as number * 3, 100)}%`}} />
                    <span className="text-[10px] mt-1">{goals}</span>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
