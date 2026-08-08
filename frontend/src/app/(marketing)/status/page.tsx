"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Activity, CheckCircle, Clock } from "lucide-react";

const services = [
  { name: "API REST", status: "operational", uptime: "99.97%" },
  { name: "GraphQL API", status: "operational", uptime: "99.95%" },
  { name: "WebSocket", status: "operational", uptime: "99.93%" },
  { name: "PostgreSQL", status: "operational", uptime: "99.99%" },
  { name: "Redis Cache", status: "operational", uptime: "99.98%" },
  { name: "ML Models", status: "operational", uptime: "99.90%" },
  { name: "Email Service", status: "operational", uptime: "99.85%" },
  { name: "CDN", status: "degraded", uptime: "99.50%" },
];

const incidents = [
  { date: "2026-08-02", title: "CDN latency increased in us-east-1", status: "monitoring", desc: "Latency spike detected. Traffic rerouted to us-west-2." },
  { date: "2026-07-28", title: "Database connection pool exhaustion", status: "resolved", desc: "Increased max_connections from 100 to 200. Monitoring added." },
];

export default function StatusPage() {
  return (
    <div className="min-h-screen bg-background p-6 max-w-3xl mx-auto space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><Activity className="h-6 w-6 text-primary" />Status da Plataforma</h1><p className="text-muted-foreground">Monitoramento em tempo real dos serviços BetVision AI</p></div>

      <div className="flex items-center gap-2">
        <span className="w-3 h-3 rounded-full bg-emerald-500 animate-pulse" />
        <span className="font-medium text-emerald-600">Todos os sistemas operacionais</span>
      </div>

      <div className="space-y-2">
        {services.map(s => (
          <Card key={s.name}><CardContent className="flex items-center justify-between py-3">
            <div className="flex items-center gap-3"><CheckCircle className={`h-4 w-4 ${s.status === "operational" ? "text-emerald-500" : s.status === "degraded" ? "text-amber-500" : "text-red-500"}`} /><span className="font-medium">{s.name}</span></div>
            <div className="flex items-center gap-3"><Badge variant={s.status === "operational" ? "success" : "warning"}>{s.status}</Badge><span className="text-sm text-muted-foreground">{s.uptime}</span></div>
          </CardContent></Card>
        ))}
      </div>

      <div>
        <h2 className="font-semibold mb-3 flex items-center gap-2"><Clock className="h-4 w-4" />Incidentes Recentes</h2>
        <div className="space-y-2">
          {incidents.map((inc, i) => (
            <Card key={i}><CardContent className="py-3"><p className="font-medium text-sm">{inc.title}</p><p className="text-xs text-muted-foreground mt-1">{inc.desc}</p><div className="flex gap-2 mt-2"><span className="text-xs text-muted-foreground">{inc.date}</span><Badge variant={inc.status === "resolved" ? "success" : "warning"} className="text-[10px]">{inc.status}</Badge></div></CardContent></Card>
          ))}
        </div>
      </div>
    </div>
  );
}
