"use client";

import { useParams } from "next/navigation";
import { useQuery } from "@tanstack/react-query";
import { catalogApi, opportunitiesApi, type MatchItem, type Opportunity } from "@/lib/api";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import {
  getScoreColorClass, getEVColorClass, formatPercent,
  formatTime, formatDate, getRiskColor,
} from "@/lib/utils";
import {
  Calendar, Clock, MapPin, Shield, Trophy,
  Target, BarChart3, Info,
} from "lucide-react";

export default function MatchDetailPage() {
  const { id } = useParams<{ id: string }>();

  const { data: match, isLoading: matchLoading } = useQuery<MatchItem>({
    queryKey: ["match", id],
    queryFn: () => catalogApi.getMatch(id),
    enabled: !!id,
  });

  const { data: oppsData, isLoading: oppsLoading } = useQuery({
    queryKey: ["match-opportunities", id],
    queryFn: () => opportunitiesApi.getMatchOpportunities(id),
    enabled: !!id,
  });

  if (matchLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-10 w-96" />
        <Skeleton className="h-48" />
        <Skeleton className="h-64" />
      </div>
    );
  }

  if (!match) {
    return (
      <div className="text-center py-16">
        <p className="text-lg text-muted-foreground">Partida não encontrada</p>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Match Header */}
      <div>
        <div className="flex items-center gap-2 mb-2">
          <Badge variant="secondary">
            {match.competition?.name || "Competição"}
          </Badge>
          <Badge variant="outline">
            {match.status === "live" ? "🔴 AO VIVO" :
             match.status === "finished" ? "✅ Encerrado" : "⏳ Agendado"}
          </Badge>
        </div>

        {/* Teams Scoreboard */}
        <Card className="overflow-hidden">
          <div className="bg-gradient-to-r from-primary/5 via-primary/10 to-primary/5 p-8">
            <div className="flex items-center justify-center gap-6 sm:gap-12">
              {/* Home Team */}
              <div className="text-center flex-1">
                <div className="w-16 h-16 mx-auto rounded-full bg-primary/10 flex items-center justify-center mb-3">
                  <Shield className="h-8 w-8 text-primary" />
                </div>
                <h2 className="text-xl sm:text-2xl font-bold">{match.home_team.name}</h2>
              </div>

              {/* Score or VS */}
              <div className="text-center">
                {match.status === "finished" ? (
                  <div className="text-4xl sm:text-5xl font-bold font-mono tabular-nums">
                    {match.home_score} - {match.away_score}
                  </div>
                ) : (
                  <div className="text-3xl font-bold text-muted-foreground">VS</div>
                )}
                <p className="text-sm text-muted-foreground mt-2">
                  {formatDate(match.kickoff_time)}
                </p>
                <p className="text-lg font-mono font-bold">
                  {formatTime(match.kickoff_time)}
                </p>
              </div>

              {/* Away Team */}
              <div className="text-center flex-1">
                <div className="w-16 h-16 mx-auto rounded-full bg-primary/10 flex items-center justify-center mb-3">
                  <Shield className="h-8 w-8 text-primary" />
                </div>
                <h2 className="text-xl sm:text-2xl font-bold">{match.away_team.name}</h2>
              </div>
            </div>
          </div>

          {/* Match Meta */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 p-4 border-t text-sm">
            <div className="flex items-center gap-2 text-muted-foreground">
              <Calendar className="h-4 w-4" />
              <span>{formatDate(match.kickoff_time)}</span>
            </div>
            <div className="flex items-center gap-2 text-muted-foreground">
              <Clock className="h-4 w-4" />
              <span>{formatTime(match.kickoff_time)}</span>
            </div>
            {match.round && (
              <div className="flex items-center gap-2 text-muted-foreground">
                <Trophy className="h-4 w-4" />
                <span>Rodada {match.round}</span>
              </div>
            )}
            <div className="flex items-center gap-2 text-muted-foreground">
              <Target className="h-4 w-4" />
              <span>{oppsData?.total_opportunities || 0} oportunidades</span>
            </div>
          </div>
        </Card>
      </div>

      {/* Market Opportunities */}
      <div>
        <h2 className="text-lg font-semibold mb-3 flex items-center gap-2">
          <BarChart3 className="h-5 w-5 text-primary" />
          Análise de Mercados
        </h2>

        {oppsLoading ? (
          <div className="space-y-3">
            {[...Array(5)].map((_, i) => <Skeleton key={i} className="h-20" />)}
          </div>
        ) : oppsData?.opportunities?.length ? (
          <div className="space-y-3">
            {oppsData.opportunities.map((opp, i) => (
              <MarketOpportunityRow key={i} opp={opp} />
            ))}
          </div>
        ) : (
          <Card>
            <CardContent className="py-8 text-center text-muted-foreground">
              <BarChart3 className="h-10 w-10 mx-auto mb-2 opacity-20" />
              <p>Nenhuma análise disponível para esta partida</p>
            </CardContent>
          </Card>
        )}
      </div>

      {/* Disclaimer */}
      <div className="text-xs text-muted-foreground text-center">
        <Info className="inline h-3 w-3 mr-1" />
        Análises baseadas em modelos estatísticos — não constituem garantia de resultado.
      </div>
    </div>
  );
}

function MarketOpportunityRow({ opp }: { opp: Opportunity }) {
  return (
    <Card className="card-hover">
      <CardContent className="flex items-center gap-4 py-4">
        <div className="flex-shrink-0">
          <span className={`score-badge font-bold ${getScoreColorClass(opp.betvision_score)}`}>
            {opp.betvision_score}
          </span>
        </div>

        <div className="flex-1">
          <p className="font-semibold">{opp.selection}</p>
          <p className="text-sm text-muted-foreground">{opp.market.replace(/-/g, " ")}</p>
          <p className="text-xs text-muted-foreground mt-0.5 italic">{opp.explanation}</p>
        </div>

        <div className="flex items-center gap-6 text-right">
          <div>
            <p className="text-xs text-muted-foreground">Odd</p>
            <p className="font-mono font-bold">{opp.best_odd}</p>
          </div>
          <div>
            <p className="text-xs text-muted-foreground">Prob</p>
            <p className="font-mono font-bold">{(opp.model_probability * 100).toFixed(0)}%</p>
          </div>
          <div>
            <p className="text-xs text-muted-foreground">EV</p>
            <p className={`font-mono font-bold ${getEVColorClass(opp.expected_value_pct)}`}>
              {formatPercent(opp.expected_value_pct)}
            </p>
          </div>
          <span className={`inline-flex items-center rounded-full px-2 py-0.5 text-xs ${getRiskColor(opp.risk_level)}`}>
            <Shield className="h-3 w-3 mr-1" />
            {opp.risk_level === "low" ? "Baixo" : opp.risk_level === "moderate" ? "Médio" : "Alto"}
          </span>
        </div>
      </CardContent>
    </Card>
  );
}
