"use client";

import { useEffect, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { opportunitiesApi, type DashboardSummary, type MatchItem, catalogApi } from "@/lib/api";
import { OpportunitiesByMarketChart, EVDistributionChart, ScoreConfidenceChart, BankrollEvolutionChart } from "@/components/dashboard/analytics-charts";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { getScoreColorClass, getEVColorClass, formatTime, formatPercent, getRiskColor } from "@/lib/utils";
import {
  Target, TrendingUp, Swords, Activity, Sparkles,
  ArrowUpRight, ArrowRight, Trophy, AlertTriangle,
} from "lucide-react";
import Link from "next/link";

export default function DashboardPage() {
  const [todayMatches, setTodayMatches] = useState<MatchItem[]>([]);

  const { data: summary, isLoading } = useQuery<DashboardSummary>({
    queryKey: ["dashboard-summary"],
    queryFn: opportunitiesApi.getDashboardSummary,
    refetchInterval: 60000,
  });

  useEffect(() => {
    catalogApi.getTodayMatches().then((res) => setTodayMatches(res.items));
  }, []);

  if (isLoading) {
    return (
      <div className="space-y-6">
        <Skeleton className="h-8 w-48" />
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[...Array(4)].map((_, i) => <Skeleton key={i} className="h-32" />)}
        </div>
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <Skeleton className="h-80" />
          <Skeleton className="h-80" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Dashboard</h1>
          <p className="text-muted-foreground">
            Visão geral das melhores oportunidades de hoje
          </p>
        </div>
        <Link
          href="/oportunidades"
          className="inline-flex items-center gap-1 text-sm text-primary hover:underline"
        >
          Ver todas <ArrowRight className="h-4 w-4" />
        </Link>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Partidas Hoje
            </CardTitle>
            <Swords className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{summary?.stats.today_matches || 0}</div>
            <p className="text-xs text-muted-foreground mt-1">
              {summary?.stats.live_matches || 0} ao vivo agora
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Oportunidades
            </CardTitle>
            <Target className="h-4 w-4 text-emerald-500" />
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">{summary?.stats.total_opportunities || 0}</div>
            <p className="text-xs text-muted-foreground mt-1">
              identificadas pelo motor
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              Melhor Score
            </CardTitle>
            <Sparkles className="h-4 w-4 text-primary" />
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">
              {summary?.top_opportunities?.[0]?.score || "-"}
            </div>
            <p className="text-xs text-muted-foreground mt-1">
              BetVision Score máximo
            </p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="flex flex-row items-center justify-between pb-2">
            <CardTitle className="text-sm font-medium text-muted-foreground">
              ROI Estimado
            </CardTitle>
            <TrendingUp className="h-4 w-4 text-muted-foreground" />
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-muted-foreground">--</div>
            <p className="text-xs text-muted-foreground mt-1">
              disponível após histórico
            </p>
          </CardContent>
        </Card>
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Top Opportunities */}
        <div className="lg:col-span-2 space-y-4">
          <h2 className="text-lg font-semibold flex items-center gap-2">
            <Trophy className="h-5 w-5 text-amber-500" />
            Melhores Oportunidades
          </h2>
          <div className="space-y-3">
            {summary?.top_opportunities?.length ? (
              summary.top_opportunities.slice(0, 5).map((opp) => (
                <Link
                  key={opp.rank}
                  href={`/oportunidades`}
                  className="block"
                >
                  <Card className="card-hover">
                    <CardContent className="flex items-center gap-4 py-4">
                      <div className="flex-shrink-0 w-10 text-center">
                        <span className={`score-badge ${getScoreColorClass(opp.score)}`}>
                          {opp.score}
                        </span>
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="font-semibold truncate">{opp.match}</p>
                        <p className="text-sm text-muted-foreground">
                          {opp.selection} • Odd {opp.odd}
                        </p>
                      </div>
                      <div className="text-right flex-shrink-0">
                        <p className={getEVColorClass(opp.ev_pct)}>
                          {formatPercent(opp.ev_pct)} EV
                        </p>
                        <Badge variant="secondary" className="text-xs">
                          {(opp.confidence * 100).toFixed(0)}% conf
                        </Badge>
                      </div>
                    </CardContent>
                  </Card>
                </Link>
              ))
            ) : (
              <Card>
                <CardContent className="py-8 text-center text-muted-foreground">
                  <Target className="h-10 w-10 mx-auto mb-2 opacity-20" />
                  <p>Nenhuma oportunidade encontrada</p>
                  <p className="text-sm">Tente ajustar os filtros ou aguarde novas partidas</p>
                </CardContent>
              </Card>
            )}
          </div>
        </div>

        {/* Sidebar: Today Matches + Alerts */}
        <div className="space-y-6">
          {/* Today's Matches */}
          <div>
            <h2 className="text-lg font-semibold mb-3 flex items-center gap-2">
              <Activity className="h-5 w-5 text-primary" />
              Jogos de Hoje
            </h2>
            <div className="space-y-2">
              {todayMatches.length > 0 ? (
                todayMatches.slice(0, 5).map((match) => (
                  <Link key={match.id} href={`/partidas/${match.id}`}>
                    <Card className="card-hover p-3">
                      <div className="flex items-center justify-between text-sm">
                        <div className="flex-1">
                          <p className="font-medium">{match.home_team.name}</p>
                          <p className="font-medium">{match.away_team.name}</p>
                        </div>
                        <div className="text-right">
                          <p className="font-mono font-bold">{formatTime(match.kickoff_time)}</p>
                          <Badge variant="outline" className="text-xs">
                            {match.status === "live" ? "AO VIVO" : "Agendado"}
                          </Badge>
                        </div>
                      </div>
                    </Card>
                  </Link>
                ))
              ) : (
                <Card>
                  <CardContent className="py-4 text-center text-sm text-muted-foreground">
                    Nenhum jogo hoje
                  </CardContent>
                </Card>
              )}
            </div>
          </div>

          {/* Responsible Gaming */}
          <Card className="border-amber-200 dark:border-amber-800 bg-amber-50/50 dark:bg-amber-950/20">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm flex items-center gap-2 text-amber-800 dark:text-amber-400">
                <AlertTriangle className="h-4 w-4" />
                Jogo Responsável
              </CardTitle>
            </CardHeader>
            <CardContent>
              <p className="text-xs text-amber-700 dark:text-amber-300">
                Probabilidades não garantem resultados. Aposte com responsabilidade.
                Nunca aposte mais do que pode perder.
              </p>
            </CardContent>
          </Card>
        </div>
      </div>

      {/* Analytics Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
        <OpportunitiesByMarketChart />
        <EVDistributionChart />
        <ScoreConfidenceChart />
        <BankrollEvolutionChart />
      </div>
    </div>
  );
}
