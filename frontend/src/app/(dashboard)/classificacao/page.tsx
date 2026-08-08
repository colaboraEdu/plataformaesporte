"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Trophy, TrendingUp, TrendingDown, Minus } from "lucide-react";
import { catalogApi, type Competition } from "@/lib/api";

// Mock standings data
const mockStandings = [
  { pos: 1, team: "Palmeiras", p: 38, j: 19, v: 12, e: 2, d: 5, gp: 35, gc: 15, sg: 20, form: ["W","W","D","L","W"] },
  { pos: 2, team: "Flamengo", p: 36, j: 19, v: 11, e: 3, d: 5, gp: 32, gc: 18, sg: 14, form: ["W","L","W","W","D"] },
  { pos: 3, team: "Botafogo", p: 34, j: 19, v: 10, e: 4, d: 5, gp: 28, gc: 20, sg: 8, form: ["W","W","W","D","L"] },
  { pos: 4, team: "Atlético MG", p: 31, j: 19, v: 9, e: 4, d: 6, gp: 30, gc: 22, sg: 8, form: ["D","W","L","W","W"] },
  { pos: 5, team: "São Paulo", p: 30, j: 19, v: 8, e: 6, d: 5, gp: 25, gc: 19, sg: 6, form: ["W","D","W","D","L"] },
  { pos: 6, team: "Internacional", p: 29, j: 19, v: 8, e: 5, d: 6, gp: 22, gc: 20, sg: 2, form: ["D","W","L","W","D"] },
  { pos: 7, team: "Corinthians", p: 27, j: 19, v: 7, e: 6, d: 6, gp: 20, gc: 22, sg: -2, form: ["L","D","W","D","W"] },
  { pos: 8, team: "Grêmio", p: 26, j: 19, v: 7, e: 5, d: 7, gp: 24, gc: 25, sg: -1, form: ["W","L","D","L","W"] },
];

const competitionNames: Record<string, string> = {
  "brasileirao-serie-a": "Brasileirão Série A",
  "premier-league": "Premier League",
  "la-liga": "La Liga",
};

export default function StandingsPage() {
  const [competition, setCompetition] = useState("brasileirao-serie-a");

  const { data: competitions } = useQuery({
    queryKey: ["competitions-standings"], queryFn: () => catalogApi.getCompetitions(),
  });

  const formColor = (r: string) => r === "W" ? "bg-emerald-500" : r === "D" ? "bg-amber-500" : "bg-red-500";

  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><Trophy className="h-6 w-6 text-primary" />Classificação</h1><p className="text-muted-foreground">Tabela de classificação dos campeonatos</p></div>

      <select className="rounded-lg border p-2" value={competition} onChange={e => setCompetition(e.target.value)}>
        {competitions?.items?.map((c: Competition) => (
          <option key={c.slug} value={c.slug}>{c.name}</option>
        ))}
      </select>

      <Card>
        <CardHeader><CardTitle>{competitionNames[competition] || competition}</CardTitle></CardHeader>
        <CardContent className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b text-left text-xs text-muted-foreground uppercase">
                <th className="p-2 w-8">#</th><th className="p-2">Time</th><th className="p-2 text-center">P</th>
                <th className="p-2 text-center">J</th><th className="p-2 text-center">V</th><th className="p-2 text-center">E</th>
                <th className="p-2 text-center">D</th><th className="p-2 text-center">GP</th><th className="p-2 text-center">GC</th>
                <th className="p-2 text-center">SG</th><th className="p-2 text-center">Últimos 5</th>
              </tr>
            </thead>
            <tbody>
              {mockStandings.map(row => (
                <tr key={row.pos} className="border-b hover:bg-secondary/50 transition-colors">
                  <td className="p-2 font-bold">{row.pos}</td>
                  <td className="p-2 font-medium">{row.team}</td>
                  <td className="p-2 text-center font-bold">{row.p}</td>
                  <td className="p-2 text-center">{row.j}</td><td className="p-2 text-center">{row.v}</td>
                  <td className="p-2 text-center">{row.e}</td><td className="p-2 text-center">{row.d}</td>
                  <td className="p-2 text-center">{row.gp}</td><td className="p-2 text-center">{row.gc}</td>
                  <td className={`p-2 text-center font-bold ${row.sg > 0 ? "text-emerald-600" : row.sg < 0 ? "text-red-600" : ""}`}>{row.sg > 0 ? "+" : ""}{row.sg}</td>
                  <td className="p-2"><div className="flex gap-1 justify-center">{row.form.map((r, i) => <span key={i} className={`w-5 h-5 rounded-full ${formColor(r)} flex items-center justify-center text-[10px] text-white font-bold`}>{r}</span>)}</div></td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
