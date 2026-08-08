"use client";

import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Code, Key, Terminal, BookOpen, Sparkles } from "lucide-react";

const endpoints = [
  { method: "GET", path: "/api/v1/catalog/countries", desc: "List all countries" },
  { method: "GET", path: "/api/v1/catalog/competitions", desc: "List competitions with filters" },
  { method: "GET", path: "/api/v1/catalog/matches", desc: "List matches (date, status, team filters)" },
  { method: "GET", path: "/api/v1/catalog/matches/today", desc: "Today's matches" },
  { method: "GET", path: "/api/v1/catalog/matches/live", desc: "Live matches" },
  { method: "GET", path: "/api/v1/catalog/matches/{id}", desc: "Match detail" },
  { method: "GET", path: "/api/v1/catalog/search?q=", desc: "Global search" },
  { method: "GET", path: "/api/v1/opportunities", desc: "Ranked opportunities (multiple filters)" },
  { method: "GET", path: "/api/v1/opportunities/match/{id}", desc: "Per-match opportunities" },
  { method: "GET", path: "/api/v1/opportunities/dashboard", desc: "Dashboard summary" },
  { method: "POST", path: "/api/v1/auth/login", desc: "JWT Authentication" },
  { method: "POST", path: "/api/v1/auth/register", desc: "User registration" },
  { method: "GET", path: "/api/v1/strategies", desc: "List user strategies" },
  { method: "POST", path: "/api/v1/strategies/{id}/backtest", desc: "Run backtest" },
];

export default function ApiDocsPage() {
  return (
    <div className="min-h-screen bg-background">
      <nav className="border-b"><div className="max-w-7xl mx-auto flex h-16 items-center justify-between px-6"><Link href="/" className="flex items-center gap-2 font-bold text-xl"><Sparkles className="h-6 w-6 text-primary" />BetVision AI</Link></div></nav>

      <div className="max-w-5xl mx-auto px-6 py-16">
        <div className="text-center mb-16">
          <Code className="h-12 w-12 mx-auto mb-4 text-primary" />
          <h1 className="text-4xl font-bold mb-4">API Documentation</h1>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto">Integre análises esportivas ao seu sistema com nossa API REST, GraphQL e WebSocket.</p>
          <div className="flex items-center justify-center gap-3 mt-6">
            <a href="http://localhost:8000/docs" target="_blank" className="inline-flex items-center gap-2 px-6 py-3 rounded-xl bg-primary text-primary-foreground font-semibold hover:opacity-90"><Terminal className="h-4 w-4" />OpenAPI (Swagger)</a>
            <a href="http://localhost:8000/redoc" target="_blank" className="inline-flex items-center gap-2 px-6 py-3 rounded-xl border font-semibold hover:bg-secondary"><BookOpen className="h-4 w-4" />ReDoc</a>
          </div>
        </div>

        <Card className="mb-8"><CardHeader><CardTitle className="flex items-center gap-2"><Key className="h-5 w-5" />Autenticação</CardTitle></CardHeader>
          <CardContent className="space-y-3 text-sm">
            <p>Todas as requisições autenticadas devem incluir o header:</p>
            <code className="block bg-secondary p-3 rounded-lg font-mono text-xs">Authorization: Bearer YOUR_ACCESS_TOKEN</code>
            <p>Obtenha um token via <code className="bg-secondary px-1 rounded">POST /api/v1/auth/login</code> ou crie uma <strong>API Key</strong> no painel.</p>
          </CardContent></Card>

        <Card><CardHeader><CardTitle>Endpoints Disponíveis</CardTitle></CardHeader>
          <CardContent>
            <div className="space-y-1">
              {endpoints.map(e => (
                <div key={e.path} className="flex items-center gap-3 p-2 rounded-lg hover:bg-secondary/50 transition-colors">
                  <Badge variant={e.method === "GET" ? "success" : e.method === "POST" ? "default" : "secondary"} className="font-mono text-[10px] w-12 justify-center">{e.method}</Badge>
                  <code className="text-sm font-mono flex-1">{e.path}</code>
                  <span className="text-xs text-muted-foreground">{e.desc}</span>
                </div>
              ))}
            </div>
          </CardContent></Card>

        <div className="mt-12 p-8 rounded-2xl bg-gradient-to-r from-primary/10 to-primary/5 text-center">
          <h2 className="text-2xl font-bold mb-2">Python SDK</h2>
          <p className="text-muted-foreground mb-4">Instale nosso SDK Python para integração rápida</p>
          <code className="inline-block bg-secondary px-6 py-3 rounded-xl font-mono text-sm">pip install betvision</code>
          <p className="text-xs text-muted-foreground mt-3">Disponível em <code className="bg-secondary px-1 rounded">sdk/betvision.py</code></p>
        </div>
      </div>
    </div>
  );
}
