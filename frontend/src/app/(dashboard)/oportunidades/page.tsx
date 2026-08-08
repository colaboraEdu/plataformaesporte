"use client";

import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { opportunitiesApi, type Opportunity } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import {
  getScoreColorClass,
  getEVColorClass,
  formatPercent,
  formatTime,
  formatDate,
  getRiskColor,
} from "@/lib/utils";
import {
  Target, TrendingUp, Filter, ArrowUpDown, Sparkles,
  Shield, BarChart3, Info,
} from "lucide-react";
import Link from "next/link";

const SORT_OPTIONS = [
  { value: "score", label: "Score" },
  { value: "ev", label: "Valor Esperado" },
  { value: "probability", label: "Probabilidade" },
  { value: "confidence", label: "Confiança" },
  { value: "risk", label: "Menor Risco" },
];

export default function OpportunitiesPage() {
  const [sortBy, setSortBy] = useState("score");
  const [minEv, setMinEv] = useState("-10");

  const { data, isLoading } = useQuery({
    queryKey: ["opportunities", { sortBy, minEv }],
    queryFn: () =>
      opportunitiesApi.getOpportunities({
        sort_by: sortBy,
        min_ev: minEv,
        limit: "50",
      }),
    refetchInterval: 120000,
  });

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2">
            <Target className="h-6 w-6 text-primary" />
            Oportunidades
          </h1>
          <p className="text-muted-foreground">
            Melhores oportunidades identificadas pelo motor BetVision
          </p>
        </div>

        {/* Sort Controls */}
        <div className="flex items-center gap-2">
          <div className="flex rounded-lg border bg-card">
            {SORT_OPTIONS.map((opt) => (
              <button
                key={opt.value}
                onClick={() => setSortBy(opt.value)}
                className={`px-3 py-1.5 text-xs font-medium transition-colors first:rounded-l-lg last:rounded-r-lg ${
                  sortBy === opt.value
                    ? "bg-primary text-primary-foreground"
                    : "hover:bg-secondary text-muted-foreground"
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Opportunities List */}
      {isLoading ? (
        <div className="space-y-3">
          {[...Array(5)].map((_, i) => (
            <Skeleton key={i} className="h-28" />
          ))}
        </div>
      ) : data?.opportunities?.length ? (
        <div className="space-y-3">
          {data.opportunities.map((opp) => (
            <OpportunityCard key={`${opp.match_id}-${opp.market}-${opp.selection_slug}`} opp={opp} />
          ))}
        </div>
      ) : (
        <Card>
          <CardContent className="py-16 text-center">
            <Target className="h-12 w-12 mx-auto mb-3 text-muted-foreground/30" />
            <p className="text-lg font-medium text-muted-foreground">
              Nenhuma oportunidade encontrada
            </p>
            <p className="text-sm text-muted-foreground mt-1">
              Tente ajustar os filtros ou aguarde novas partidas
            </p>
          </CardContent>
        </Card>
      )}

      {/* Disclaimer */}
      <div className="text-xs text-muted-foreground text-center space-y-1">
        <p>
          <Info className="inline h-3 w-3 mr-1" />
          As probabilidades são estimativas baseadas em modelos estatísticos e não garantem resultados.
        </p>
        <p>
          Desempenho passado não garante desempenho futuro. Aposte com responsabilidade.
        </p>
      </div>
    </div>
  );
}

function OpportunityCard({ opp }: { opp: Opportunity }) {
  return (
    <Link href={`/partidas/${opp.match_id}`} className="block">
      <Card className="card-hover group">
        <CardContent className="p-5">
          <div className="flex items-start gap-4">
            {/* Rank & Score */}
            <div className="flex-shrink-0 flex flex-col items-center gap-1 min-w-[60px]">
              <span className="text-xs text-muted-foreground">#{opp.rank}</span>
              <span className={`score-badge text-lg font-bold ${getScoreColorClass(opp.betvision_score)}`}>
                {opp.betvision_score}
              </span>
              <span className="text-[10px] text-muted-foreground">Score</span>
            </div>

            {/* Match Info */}
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2 mb-1">
                <Badge variant="outline" className="text-[10px]">
                  {opp.competition}
                </Badge>
                <span className="text-xs text-muted-foreground">
                  {formatDate(opp.kickoff_time)} {formatTime(opp.kickoff_time)}
                </span>
              </div>
              <h3 className="font-semibold text-base group-hover:text-primary transition-colors">
                {opp.home_team} vs {opp.away_team}
              </h3>
              <p className="text-sm text-muted-foreground mt-0.5">
                {opp.selection} • {opp.market.replace(/-/g, " ")}
              </p>
              <p className="text-xs text-muted-foreground mt-1 line-clamp-1 italic">
                &ldquo;{opp.explanation}&rdquo;
              </p>
            </div>

            {/* Metrics */}
            <div className="flex-shrink-0 grid grid-cols-2 gap-x-6 gap-y-1 text-right min-w-[160px]">
              <div>
                <p className="text-xs text-muted-foreground">Odd</p>
                <p className="font-mono font-bold">{opp.best_odd}</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">EV</p>
                <p className={`font-mono font-bold ${getEVColorClass(opp.expected_value_pct)}`}>
                  {formatPercent(opp.expected_value_pct)}
                </p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Prob</p>
                <p className="font-mono font-bold">{(opp.model_probability * 100).toFixed(0)}%</p>
              </div>
              <div>
                <p className="text-xs text-muted-foreground">Conf</p>
                <p className="font-mono font-bold">{(opp.confidence * 100).toFixed(0)}%</p>
              </div>
            </div>

            {/* Risk + Bookmaker */}
            <div className="flex-shrink-0 flex flex-col items-end gap-1 min-w-[90px]">
              <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs ${getRiskColor(opp.risk_level)}`}>
                <Shield className="h-3 w-3 mr-1" />
                {opp.risk_level === "low" ? "Baixo" : opp.risk_level === "moderate" ? "Médio" : opp.risk_level === "high" ? "Alto" : "Muito Alto"}
              </span>
              <span className="text-xs text-muted-foreground">{opp.best_bookmaker}</span>
            </div>
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}
