"use client";

import { useQuery } from "@tanstack/react-query";
import { catalogApi, type MatchItem } from "@/lib/api";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { formatDate, formatTime } from "@/lib/utils";
import { Swords, Shield } from "lucide-react";
import Link from "next/link";
import { useState } from "react";

export default function MatchesPage() {
  const [filter, setFilter] = useState<string>("");

  const { data, isLoading } = useQuery({
    queryKey: ["matches", filter],
    queryFn: () =>
      catalogApi.getMatches({
        status: filter || "",
        page_size: "50",
      }),
  });

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight flex items-center gap-2">
          <Swords className="h-6 w-6 text-primary" />
          Jogos
        </h1>
        <p className="text-muted-foreground">Todas as partidas disponíveis para análise</p>
      </div>

      {/* Status Filter */}
      <div className="flex gap-2">
        {["", "scheduled", "live", "finished"].map((status) => (
          <button
            key={status}
            onClick={() => setFilter(status)}
            className={`px-4 py-1.5 rounded-lg text-sm font-medium transition-colors ${
              filter === status
                ? "bg-primary text-primary-foreground"
                : "bg-secondary text-muted-foreground hover:text-foreground"
            }`}
          >
            {status === "" ? "Todos" :
             status === "scheduled" ? "Agendados" :
             status === "live" ? "Ao Vivo" : "Encerrados"}
          </button>
        ))}
      </div>

      {isLoading ? (
        <div className="space-y-2">
          {[...Array(8)].map((_, i) => (
            <Skeleton key={i} className="h-16" />
          ))}
        </div>
      ) : (
        <div className="space-y-2">
          {data?.items.map((match) => (
            <MatchRow key={match.id} match={match} />
          ))}
          {data?.items.length === 0 && (
            <Card>
              <CardContent className="py-8 text-center text-muted-foreground">
                Nenhum jogo encontrado
              </CardContent>
            </Card>
          )}
        </div>
      )}
    </div>
  );
}

function MatchRow({ match }: { match: MatchItem }) {
  return (
    <Link href={`/partidas/${match.id}`}>
      <Card className="card-hover">
        <CardContent className="flex items-center gap-4 py-3">
          <div className="flex-1 flex items-center gap-4">
            <div className="text-right flex-1">
              <p className="font-semibold">{match.home_team.name}</p>
            </div>

            <div className="text-center min-w-[80px]">
              {match.status === "finished" ? (
                <span className="text-xl font-bold font-mono">
                  {match.home_score} - {match.away_score}
                </span>
              ) : (
                <span className="text-xs text-muted-foreground">VS</span>
              )}
              <p className="text-xs text-muted-foreground">
                {formatTime(match.kickoff_time)}
              </p>
            </div>

            <div className="flex-1">
              <p className="font-semibold">{match.away_team.name}</p>
            </div>
          </div>

          <div className="flex items-center gap-2 flex-shrink-0">
            <Badge variant="secondary" className="text-xs">
              {match.competition?.name || "N/A"}
            </Badge>
            <Badge variant={match.status === "live" ? "destructive" : "outline"} className="text-xs">
              {match.status === "live" ? "AO VIVO" :
               match.status === "finished" ? "Fim" : formatDate(match.kickoff_time)}
            </Badge>
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}
