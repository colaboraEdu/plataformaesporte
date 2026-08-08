"use client";

import { useEffect, useState, useRef } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Radio, Wifi, WifiOff, Clock, Activity } from "lucide-react";
import { catalogApi, type MatchItem } from "@/lib/api";

interface LiveMatch extends MatchItem {
  elapsed?: number;
}

export default function LiveTrackerPage() {
  const [matches, setMatches] = useState<LiveMatch[]>([]);
  const [connected, setConnected] = useState(false);
  const [lastUpdate, setLastUpdate] = useState<string>("");
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    // Load initial matches
    catalogApi.getMatches({ status: "scheduled", page_size: "10" }).then(res => {
      setMatches(res.items.map(m => ({ ...m, elapsed: 0 })));
    });

    // Connect WebSocket
    const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsUrl = `${protocol}//localhost:8000/ws/live`;
    const ws = new WebSocket(wsUrl);

    ws.onopen = () => setConnected(true);
    ws.onclose = () => setConnected(false);
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data);
      if (data.type === "live_update" && data.matches) {
        setLastUpdate(new Date().toLocaleTimeString("pt-BR"));
      }
    };

    wsRef.current = ws;
    return () => ws.close();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2">
            <Radio className="h-6 w-6 text-primary animate-pulse" />
            Ao Vivo
          </h1>
          <p className="text-muted-foreground">Acompanhe as partidas em tempo real</p>
        </div>
        <div className="flex items-center gap-3">
          {connected ? (
            <Badge variant="success" className="gap-1"><Wifi className="h-3 w-3" /> Conectado</Badge>
          ) : (
            <Badge variant="destructive" className="gap-1"><WifiOff className="h-3 w-3" /> Desconectado</Badge>
          )}
          {lastUpdate && (
            <span className="text-xs text-muted-foreground flex items-center gap-1">
              <Clock className="h-3 w-3" /> {lastUpdate}
            </span>
          )}
        </div>
      </div>

      {!matches.length ? (
        <div className="space-y-3">{[...Array(5)].map((_, i) => <Skeleton key={i} className="h-20" />)}</div>
      ) : (
        <div className="space-y-3">
          {matches.map(match => (
            <Card key={match.id} className={match.status === "live" ? "border-red-500/50 animate-pulse-subtle" : ""}>
              <CardContent className="flex items-center gap-4 py-4">
                <div className="flex-1 text-center">
                  <p className="font-bold text-lg">{match.home_team.name}</p>
                </div>
                <div className="text-center min-w-[100px]">
                  {match.status === "live" ? (
                    <>
                      <div className="flex items-center justify-center gap-2">
                        <span className="text-2xl font-bold font-mono">{match.home_score || 0}</span>
                        <span className="text-muted-foreground">-</span>
                        <span className="text-2xl font-bold font-mono">{match.away_score || 0}</span>
                      </div>
                      <Badge variant="destructive" className="mt-1 text-[10px]">
                        <Activity className="h-3 w-3 mr-1" /> AO VIVO {(match.elapsed || 0)}&apos;
                      </Badge>
                    </>
                  ) : (
                    <div className="text-center">
                      <p className="text-xs text-muted-foreground">VS</p>
                      <Badge variant="secondary" className="mt-1 text-[10px]">
                        {new Date(match.kickoff_time).toLocaleTimeString("pt-BR", { hour: "2-digit", minute: "2-digit" })}
                      </Badge>
                    </div>
                  )}
                </div>
                <div className="flex-1 text-center">
                  <p className="font-bold text-lg">{match.away_team.name}</p>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
