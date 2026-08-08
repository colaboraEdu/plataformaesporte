"use client";

import { Card, CardContent } from "@/components/ui/card";
import { Heart, Star } from "lucide-react";

export default function FavoritesPage() {
  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><Heart className="h-6 w-6 text-primary" />Favoritos</h1><p className="text-muted-foreground">Times, campeonatos e estratégias salvos</p></div>

      <Card><CardContent className="py-16 text-center">
        <Star className="h-12 w-12 mx-auto mb-3 text-muted-foreground/30" />
        <p className="text-lg font-medium text-muted-foreground">Nenhum favorito ainda</p>
        <p className="text-sm text-muted-foreground mt-1">Favorite partidas e estratégias para acessá-las rapidamente</p>
      </CardContent></Card>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {["Times Favoritos", "Campeonatos", "Estratégias"].map(section => (
          <Card key={section}><CardContent className="py-6 text-center text-muted-foreground text-sm">{section}<br /><span className="text-xs">vazio</span></CardContent></Card>
        ))}
      </div>
    </div>
  );
}
