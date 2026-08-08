"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Database, Wifi, WifiOff, Clock, Activity } from "lucide-react";

const mockProviders = [
  { name: "The Odds API", type: "odds", status: "healthy", latency: 120, uptime: "99.9%", lastCheck: "2 min ago", callsToday: 15420, cost: "$12.50" },
  { name: "API-Football", type: "sports_data", status: "healthy", latency: 85, uptime: "99.7%", lastCheck: "1 min ago", callsToday: 8900, cost: "$0 (free tier)" },
  { name: "Sportmonks", type: "statistics", status: "degraded", latency: 450, uptime: "98.5%", lastCheck: "5 min ago", callsToday: 3200, cost: "$8.20" },
  { name: "WeatherAPI", type: "weather", status: "healthy", latency: 65, uptime: "99.99%", lastCheck: "3 min ago", callsToday: 2100, cost: "$0 (free tier)" },
  { name: "OpenAI (Hermes)", type: "ai", status: "healthy", latency: 890, uptime: "99.5%", lastCheck: "1 min ago", callsToday: 450, cost: "$3.80" },
  { name: "SendGrid", type: "email", status: "healthy", latency: 200, uptime: "99.8%", lastCheck: "4 min ago", callsToday: 85, cost: "$0.50" },
];

export default function ProvidersPage() {
  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><Database className="h-6 w-6 text-primary" />Provedores de Dados</h1><p className="text-muted-foreground">Monitoramento de integrações externas (§23.4)</p></div>

      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-4">
        {[["Total", "6"], ["Healthy", "5"], ["Degraded", "1"], ["Down", "0"], ["Latency Avg", "302ms"], ["Calls Today", "30.2K"]].map(([l, v]) => (
          <Card key={l as string}><CardContent className="pt-4 text-center"><p className="text-xl font-bold">{v}</p><p className="text-[10px] text-muted-foreground">{l as string}</p></CardContent></Card>
        ))}
      </div>

      <div className="space-y-3">
        {mockProviders.map(p => (
          <Card key={p.name} className={p.status === "degraded" ? "border-amber-500/50" : ""}>
            <CardContent className="flex items-center gap-4 py-4">
              <div className={`w-3 h-3 rounded-full ${p.status === "healthy" ? "bg-emerald-500" : "bg-amber-500"}`} />
              <div className="flex-1"><p className="font-semibold">{p.name}</p><p className="text-xs text-muted-foreground">{p.type}</p></div>
              <div className="flex items-center gap-4 text-sm">
                <span className="flex items-center gap-1"><Clock className="h-3 w-3" />{p.latency}ms</span>
                <span>{p.callsToday.toLocaleString()} calls</span>
                <span className="text-muted-foreground">{p.cost}</span>
                <Badge variant={p.status === "healthy" ? "success" : "warning"}>{p.status}</Badge>
                <span className="text-xs text-muted-foreground">{p.lastCheck}</span>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
