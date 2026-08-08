"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { FileText, Download, TrendingUp, BarChart3, FileSpreadsheet, FileJson } from "lucide-react";
import { API_BASE, getToken } from "@/lib/api";

export default function ReportsPage() {
  const [loading, setLoading] = useState<string | null>(null);

  const download = async (url: string, filename: string) => {
    setLoading(filename);
    try {
      const res = await fetch(`${API_BASE}/api/v1${url}`, {
        headers: { Authorization: `Bearer ${getToken()}` },
      });
      const blob = await res.blob();
      const a = document.createElement("a");
      a.href = URL.createObjectURL(blob);
      a.download = filename;
      a.click();
    } finally { setLoading(null); }
  };

  const reports = [
    { title: "Oportunidades (CSV)", desc: "Lista completa de oportunidades em formato CSV", icon: FileSpreadsheet, url: "/exports/opportunities/csv?limit=200", filename: "oportunidades.csv" },
    { title: "Relatório de Oportunidades (HTML/PDF)", desc: "Relatório formatado com métricas e ranking", icon: FileText, url: "/reports/opportunities/pdf?limit=20", filename: "relatorio-oportunidades.html" },
    { title: "Relatório de Desempenho (JSON)", desc: "Métricas de performance do usuário", icon: FileJson, url: "/exports/performance/summary", filename: "desempenho.json" },
    { title: "Relatório de Backtest", desc: "Resultados detalhados do último backtest", icon: BarChart3, url: "/reports/performance/pdf", filename: "backtest.html" },
  ];

  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><FileText className="h-6 w-6 text-primary" />Relatórios e Exportações</h1><p className="text-muted-foreground">Exporte dados em CSV, JSON e PDF/HTML</p></div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {reports.map(r => (
          <Card key={r.title} className="hover:shadow-md transition-shadow">
            <CardHeader><CardTitle className="flex items-center gap-2 text-base"><r.icon className="h-5 w-5 text-primary" />{r.title}</CardTitle></CardHeader>
            <CardContent>
              <p className="text-sm text-muted-foreground mb-4">{r.desc}</p>
              <Button variant="outline" className="w-full" onClick={() => download(r.url, r.filename)} loading={loading === r.filename}>
                <Download className="h-4 w-4" /> {loading === r.filename ? "Baixando..." : "Download"}
              </Button>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card>
        <CardHeader><CardTitle className="flex items-center gap-2"><TrendingUp className="h-5 w-5" />Métricas de Uso</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
            {[
              ["Relatórios Gerados", "12"], ["Downloads CSV", "8"], ["Exports JSON", "3"], ["PDFs Gerados", "1"],
            ].map(([l, v]) => (
              <div key={l as string} className="text-center p-4 rounded-xl bg-secondary/50">
                <p className="text-2xl font-bold">{v}</p><p className="text-xs text-muted-foreground">{l}</p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
