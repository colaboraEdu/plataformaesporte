"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Store, TrendingUp, Star, Download, Eye } from "lucide-react";

const strategies = [
  { name: "Over 2.5 Europeu", author: "Analista Pro", roi: "+12.3%", entries: 450, rating: 4.8, downloads: 1230, desc: "Foco em ligas europeias com alta média de gols. Filtro: Over 2.5, odd 1.60-2.10, prob > 60%" },
  { name: "Dupla Chance Brasileirão", author: "BetMaster", roi: "+8.7%", entries: 320, rating: 4.5, downloads: 890, desc: "Dupla chance em jogos do Brasileirão com favoritismo claro. Odd 1.20-1.50" },
  { name: "BTTS Premier League", author: "SoccerStats", roi: "+15.1%", entries: 180, rating: 4.9, downloads: 670, desc: "Ambas marcam na Premier League. Foco em times com defesas frágeis." },
  { name: "Under 2.5 Italiano", author: "CalcioAnalyst", roi: "+6.2%", entries: 560, rating: 4.2, downloads: 450, desc: "Under 2.5 na Serie A. Jogos entre times de meio de tabela." },
];

export default function MarketplacePage() {
  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><Store className="h-6 w-6 text-primary" />Marketplace de Estratégias</h1><p className="text-muted-foreground">Estratégias compartilhadas pela comunidade (§38 Fase 6)</p></div>

      <div className="space-y-4">
        {strategies.map(s => (
          <Card key={s.name} className="hover:shadow-md transition-shadow">
            <CardContent className="flex items-start gap-4 py-5">
              <div className="flex-1"><div className="flex items-center gap-2 mb-1"><h3 className="font-semibold">{s.name}</h3><Badge variant="secondary" className="text-[10px]">por {s.author}</Badge></div>
                <p className="text-sm text-muted-foreground mb-3">{s.desc}</p>
                <div className="flex items-center gap-4 text-sm">
                  <span className="text-emerald-600 font-bold">{s.roi} ROI</span>
                  <span className="text-muted-foreground">{s.entries} entradas</span>
                  <span className="flex items-center gap-1"><Star className="h-3 w-3 text-amber-500 fill-amber-500" />{s.rating}</span>
                </div>
              </div>
              <div className="flex flex-col items-end gap-2">
                <span className="flex items-center gap-1 text-xs text-muted-foreground"><Download className="h-3 w-3" />{s.downloads}</span>
                <Button size="sm" variant="outline"><Eye className="h-3 w-3 mr-1" />Ver Detalhes</Button>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <Card className="border-primary/30 bg-primary/5"><CardContent className="py-6 text-center">
        <Store className="h-8 w-8 mx-auto mb-2 text-primary/50" />
        <p className="font-medium">Compartilhe suas estratégias</p>
        <p className="text-sm text-muted-foreground mt-1">Em breve: publique suas estratégias e ganhe reconhecimento da comunidade</p>
        <Button variant="outline" size="sm" className="mt-3" disabled>Em Breve</Button>
      </CardContent></Card>
    </div>
  );
}
