"use client";

import { useState, useEffect, useCallback } from "react";
import { useRouter } from "next/navigation";
import {
  LayoutDashboard, Target, Swords, Radio, TrendingUp,
  Bell, Heart, Settings, User, Search, Wallet, History,
  BarChart3, Sparkles, FileText, Shield, BookOpen, Dices, Trophy,
} from "lucide-react";

interface Command {
  id: string; label: string; icon: React.ElementType; action: () => void; shortcut?: string;
}

export function CommandPalette() {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const router = useRouter();

  const commands: Command[] = [
    { id: "dashboard", label: "Dashboard", icon: LayoutDashboard, action: () => router.push("/dashboard"), shortcut: "G D" },
    { id: "opportunities", label: "Oportunidades", icon: Target, action: () => router.push("/oportunidades"), shortcut: "G O" },
    { id: "matches", label: "Jogos", icon: Swords, action: () => router.push("/jogos"), shortcut: "G J" },
    { id: "live", label: "Ao Vivo", icon: Radio, action: () => router.push("/ao-vivo") },
    { id: "strategies", label: "Estratégias", icon: TrendingUp, action: () => router.push("/estrategias"), shortcut: "G E" },
    { id: "backtesting", label: "Backtesting", icon: BarChart3, action: () => router.push("/estrategias") },
    { id: "bankroll", label: "Banca", icon: Wallet, action: () => router.push("/banca"), shortcut: "G B" },
    { id: "alerts", label: "Alertas", icon: Bell, action: () => router.push("/alertas") },
    { id: "history", label: "Histórico", icon: History, action: () => router.push("/historico") },
    { id: "favorites", label: "Favoritos", icon: Heart, action: () => router.push("/favoritos") },
    { id: "simulator", label: "Simulador Monte Carlo", icon: Dices, action: () => router.push("/simulador") },
    { id: "confrontos", label: "Confrontos Diretos", icon: Swords, action: () => router.push("/confrontos") },
    { id: "classificacao", label: "Classificação", icon: Trophy, action: () => router.push("/classificacao") },
    { id: "profile", label: "Perfil", icon: User, action: () => router.push("/perfil") },
    { id: "settings", label: "Configurações", icon: Settings, action: () => router.push("/perfil") },
    { id: "educational", label: "Centro Educacional", icon: BookOpen, action: () => router.push("/educacional") },
    { id: "api-docs", label: "API Documentation", icon: FileText, action: () => window.open("http://localhost:8000/docs", "_blank") },
    { id: "hermes", label: "Hermes Agent (Chat IA)", icon: Sparkles, action: () => {} },
  ];

  const filtered = query
    ? commands.filter(c => c.label.toLowerCase().includes(query.toLowerCase()))
    : commands;

  useEffect(() => {
    const handler = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        setOpen(prev => !prev);
      }
      if (e.key === "Escape") setOpen(false);
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, []);

  if (!open) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-start justify-center pt-[20vh]">
      <div className="fixed inset-0 bg-black/50" onClick={() => setOpen(false)} />
      <div className="relative w-full max-w-lg bg-card border rounded-2xl shadow-2xl overflow-hidden">
        <div className="flex items-center gap-2 px-4 py-3 border-b">
          <Search className="h-4 w-4 text-muted-foreground" />
          <input
            autoFocus
            className="flex-1 bg-transparent outline-none text-sm"
            placeholder="Digite um comando ou navegue..."
            value={query}
            onChange={e => setQuery(e.target.value)}
          />
          <kbd className="text-[10px] px-1.5 py-0.5 rounded bg-secondary text-muted-foreground">ESC</kbd>
        </div>
        <div className="max-h-80 overflow-y-auto p-2">
          {filtered.map(cmd => (
            <button
              key={cmd.id}
              className="flex items-center gap-3 w-full px-3 py-2.5 rounded-lg text-sm hover:bg-secondary transition-colors text-left"
              onClick={() => { cmd.action(); setOpen(false); }}
            >
              <cmd.icon className="h-4 w-4 text-muted-foreground" />
              <span className="flex-1">{cmd.label}</span>
              {cmd.shortcut && <kbd className="text-[10px] px-1.5 py-0.5 rounded bg-secondary text-muted-foreground">{cmd.shortcut}</kbd>}
            </button>
          ))}
          {!filtered.length && <p className="text-sm text-muted-foreground text-center py-4">Nenhum resultado</p>}
        </div>
        <div className="px-4 py-2 border-t text-[10px] text-muted-foreground flex gap-3">
          <span>↑↓ Navegar</span><span>↵ Selecionar</span><span>ESC Fechar</span>
        </div>
      </div>
    </div>
  );
}
