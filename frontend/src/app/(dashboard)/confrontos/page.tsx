"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Swords, TrendingUp, Shield, Target } from "lucide-react";
import { catalogApi, type Team } from "@/lib/api";
import { TeamRadarComparison } from "@/components/dashboard/analytics-charts";

export default function HeadToHeadPage() {
  const [team1, setTeam1] = useState("");
  const [team2, setTeam2] = useState("");

  const { data: teams } = useQuery({
    queryKey: ["teams-h2h"], queryFn: () => catalogApi.getTeams({ page_size: "50" }),
  });

  const h2hMock = team1 && team2 ? {
    totalMatches: 12,
    team1Wins: 5, draws: 3, team2Wins: 4,
    team1Goals: 18, team2Goals: 15,
    lastMatches: [
      { date: "2026-07-15", home: team1, away: team2, score: "2-1" },
      { date: "2026-03-10", home: team2, away: team1, score: "1-1" },
      { date: "2025-11-20", home: team1, away: team2, score: "3-0" },
      { date: "2025-06-05", home: team2, away: team1, score: "2-1" },
      { date: "2025-02-14", home: team1, away: team2, score: "1-2" },
    ],
  } : null;

  const selectedTeam1 = teams?.find((t: Team) => t.id === team1);
  const selectedTeam2 = teams?.find((t: Team) => t.id === team2);

  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><Swords className="h-6 w-6 text-primary" />Confrontos Diretos</h1><p className="text-muted-foreground">Compare o histórico entre duas equipes</p></div>

      <Card>
        <CardContent className="py-6">
          <div className="grid grid-cols-2 gap-4">
            <div><label className="text-sm font-medium">Equipe 1</label>
              <select className="w-full rounded-lg border p-2 mt-1" value={team1} onChange={e => setTeam1(e.target.value)}>
                <option value="">Selecione...</option>
                {teams?.map((t: Team) => <option key={t.id} value={t.id}>{t.name}</option>)}
              </select>
            </div>
            <div><label className="text-sm font-medium">Equipe 2</label>
              <select className="w-full rounded-lg border p-2 mt-1" value={team2} onChange={e => setTeam2(e.target.value)}>
                <option value="">Selecione...</option>
                {teams?.map((t: Team) => <option key={t.id} value={t.id}>{t.name}</option>)}
              </select>
            </div>
          </div>
        </CardContent>
      </Card>

      {h2hMock && selectedTeam1 && selectedTeam2 && (
        <div className="space-y-6">
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            {[
              ["Jogos", h2hMock.totalMatches],
              ["Vitórias " + selectedTeam1.name, h2hMock.team1Wins],
              ["Empates", h2hMock.draws],
              ["Vitórias " + selectedTeam2.name, h2hMock.team2Wins],
            ].map(([label, value]) => (
              <Card key={label as string}><CardContent className="pt-6 text-center"><p className="text-xs text-muted-foreground">{label}</p><p className="text-2xl font-bold">{value}</p></CardContent></Card>
            ))}
          </div>

          <TeamRadarComparison homeTeam={selectedTeam1.name} awayTeam={selectedTeam2.name} />

          <Card>
            <CardHeader><CardTitle>Últimos Confrontos</CardTitle></CardHeader>
            <CardContent>
              <div className="space-y-2">
                {h2hMock.lastMatches.map((m, i) => (
                  <div key={i} className="flex items-center justify-between py-2 border-b last:border-0">
                    <span className="text-sm text-muted-foreground">{m.date}</span>
                    <span className="font-medium">{m.home} vs {m.away}</span>
                    <Badge variant="secondary" className="font-mono">{m.score}</Badge>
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
