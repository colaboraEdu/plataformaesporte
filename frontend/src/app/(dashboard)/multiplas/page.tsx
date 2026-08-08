"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Layers, Plus, Trash2, Calculator, AlertTriangle } from "lucide-react";
import { catalogApi, opportunitiesApi, type MatchItem, type Opportunity } from "@/lib/api";

interface MultiSelection { matchId: string; matchName: string; market: string; selection: string; odd: number; prob: number; }

export default function MultiBetPage() {
  const [selections, setSelections] = useState<MultiSelection[]>([]);
  const [targetOdd, setTargetOdd] = useState("");

  const { data: matches } = useQuery({ queryKey: ["matches-multi"], queryFn: () => catalogApi.getMatches({ page_size: "30" }) });
  const { data: opps } = useQuery({ queryKey: ["opps-multi"], queryFn: () => opportunitiesApi.getOpportunities({ limit: "50", min_ev: "-20" }) });

  const addSelection = (opp: Opportunity) => {
    if (selections.find(s => s.matchId === opp.match_id && s.market === opp.market && s.selection === opp.selection_slug)) return;
    setSelections([...selections, {
      matchId: opp.match_id, matchName: `${opp.home_team} vs ${opp.away_team}`,
      market: opp.market, selection: opp.selection_slug, odd: opp.best_odd, prob: opp.model_probability,
    }]);
  };

  const remove = (i: number) => setSelections(selections.filter((_, idx) => idx !== i));

  const combined = selections.reduce((acc, s) => ({ odd: acc.odd * s.odd, prob: acc.prob * s.prob }), { odd: 1, prob: 1 });
  const fairOdd = combined.prob > 0 ? 1 / combined.prob : 999;
  const ev = ((combined.prob * combined.odd) - 1) * 100;
  const hasCorrelation = new Set(selections.map(s => s.matchId)).size !== selections.length;

  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><Layers className="h-6 w-6 text-primary" />Construtor de Múltiplas</h1><p className="text-muted-foreground">Combine seleções de diferentes partidas (§15 cross-match)</p></div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-4">
          <Card><CardHeader><CardTitle>Suas Seleções ({selections.length})</CardTitle></CardHeader>
            <CardContent className="space-y-2">
              {selections.map((s, i) => (
                <div key={i} className="flex items-center justify-between p-3 rounded-lg border">
                  <div><p className="font-medium text-sm">{s.matchName}</p><p className="text-xs text-muted-foreground">{s.market}: {s.selection} @{s.odd}</p></div>
                  <Button variant="ghost" size="icon" onClick={() => remove(i)}><Trash2 className="h-4 w-4 text-destructive" /></Button>
                </div>
              ))}
              {!selections.length && <p className="text-sm text-muted-foreground text-center py-4">Selecione oportunidades abaixo para montar sua múltipla</p>}
            </CardContent>
          </Card>

          {selections.length >= 2 && (
            <Card className={hasCorrelation ? "border-amber-500/50" : "border-primary/30"}>
              <CardHeader><CardTitle className="flex items-center gap-2"><Calculator className="h-5 w-5" />Resultado da Múltipla</CardTitle></CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-4">
                  {[["Odd Combinada", combined.odd.toFixed(2)], ["Prob. Estimada", `${(combined.prob*100).toFixed(1)}%`], ["Odd Justa", fairOdd.toFixed(2)], ["EV", `${ev >= 0 ? "+" : ""}${ev.toFixed(1)}%`]].map(([l, v]) => (
                    <div key={l as string} className="text-center p-3 rounded-lg bg-secondary/50"><p className="text-xs text-muted-foreground">{l}</p><p className="text-xl font-bold">{v}</p></div>
                  ))}
                </div>
                {hasCorrelation && (
                  <div className="mt-4 p-3 rounded-lg bg-amber-50 dark:bg-amber-950/30 text-amber-700 dark:text-amber-300 text-sm flex items-center gap-2">
                    <AlertTriangle className="h-4 w-4" /> Seleções da mesma partida detectadas — probabilidade conjunta pode não ser precisa.
                  </div>
                )}
              </CardContent>
            </Card>
          )}
        </div>

        <div className="space-y-2">
          <div className="flex gap-2 mb-3"><Input placeholder="Odd alvo (opcional)" type="number" step="0.1" value={targetOdd} onChange={e => setTargetOdd(e.target.value)} className="text-sm" /></div>
          <h3 className="font-semibold text-sm mb-2">Oportunidades Disponíveis</h3>
          <div className="space-y-1 max-h-[600px] overflow-y-auto">
            {(opps?.opportunities || []).slice(0, 30).map(o => (
              <button key={`${o.match_id}-${o.market}-${o.selection_slug}`} onClick={() => addSelection(o)}
                className="w-full text-left p-2 rounded-lg border hover:border-primary/50 hover:bg-secondary/30 transition-colors text-sm">
                <p className="font-medium truncate">{o.home_team} vs {o.away_team}</p>
                <div className="flex items-center justify-between mt-1"><span className="text-xs text-muted-foreground">{o.selection} • {o.market}</span><Badge variant="secondary" className="text-[10px]">@{o.best_odd}</Badge></div>
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
