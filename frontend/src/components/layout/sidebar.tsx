"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import {
  LayoutDashboard,
  Target,
  Swords,
  Radio,
  Trophy,
  Layers,
  FileText,
  History,
  Bell,
  Heart,
  Settings,
  BarChart3,
  TrendingUp,
  ChevronLeft,
  ChevronRight,
  Wallet,
  Sparkles,
  CreditCard,
} from "lucide-react";
import { useState } from "react";

const navigation = [
  {
    section: "Principal",
    items: [
      { name: "Dashboard", href: "/dashboard", icon: LayoutDashboard },
      { name: "Oportunidades", href: "/oportunidades", icon: Target },
      { name: "Jogos", href: "/jogos", icon: Swords },
      { name: "Ao Vivo", href: "/ao-vivo", icon: Radio },
      { name: "Confrontos", href: "/confrontos", icon: Swords },
      { name: "Classificação", href: "/classificacao", icon: Trophy },
      { name: "Múltiplas", href: "/multiplas", icon: Layers },
    ],
  },
  {
    section: "Análise",
    items: [
      { name: "Estratégias", href: "/estrategias", icon: TrendingUp },
      { name: "Backtesting", href: "/backtesting", icon: BarChart3 },
      { name: "Histórico", href: "/historico", icon: History },
    ],
  },
  {
    section: "Gestão",
    items: [
      { name: "Banca", href: "/banca", icon: Wallet },
      { name: "Alertas", href: "/alertas", icon: Bell },
      { name: "Favoritos", href: "/favoritos", icon: Heart },
      { name: "Relatórios", href: "/relatorios", icon: FileText },
    ],
  },
  {
    section: "Conta",
    items: [
      { name: "Assinatura", href: "/assinatura", icon: CreditCard },
      { name: "Perfil", href: "/perfil", icon: Settings },
    ],
  },
];

export function Sidebar() {
  const pathname = usePathname();
  const [collapsed, setCollapsed] = useState(false);

  return (
    <aside
      className={cn(
        "fixed left-0 top-0 z-40 h-screen border-r bg-card transition-all duration-300",
        collapsed ? "w-16" : "w-60"
      )}
    >
      {/* Logo */}
      <div className="flex h-14 items-center justify-between border-b px-4">
        {!collapsed && (
          <Link href="/dashboard" className="flex items-center gap-2 font-bold text-lg">
            <Sparkles className="h-5 w-5 text-primary" />
            <span>BetVision</span>
          </Link>
        )}
        {collapsed && (
          <Link href="/dashboard" className="mx-auto">
            <Sparkles className="h-5 w-5 text-primary" />
          </Link>
        )}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="rounded-lg p-1 hover:bg-secondary text-muted-foreground"
        >
          {collapsed ? <ChevronRight className="h-4 w-4" /> : <ChevronLeft className="h-4 w-4" />}
        </button>
      </div>

      {/* Navigation */}
      <nav className="flex-1 overflow-y-auto p-3 space-y-6">
        {navigation.map((group) => (
          <div key={group.section}>
            {!collapsed && (
              <h3 className="mb-2 px-3 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
                {group.section}
              </h3>
            )}
            <ul className="space-y-1">
              {group.items.map((item) => {
                const isActive = pathname === item.href || pathname?.startsWith(item.href + "/");
                return (
                  <li key={item.href}>
                    <Link
                      href={item.href}
                      className={cn(
                        "flex items-center gap-3 rounded-lg px-3 py-2 text-sm font-medium transition-colors",
                        isActive
                          ? "bg-primary/10 text-primary"
                          : "text-muted-foreground hover:bg-secondary hover:text-foreground",
                        collapsed && "justify-center px-2"
                      )}
                      title={collapsed ? item.name : undefined}
                    >
                      <item.icon className="h-5 w-5 flex-shrink-0" />
                      {!collapsed && <span>{item.name}</span>}
                    </Link>
                  </li>
                );
              })}
            </ul>
          </div>
        ))}
      </nav>

      {/* Footer */}
      {!collapsed && (
        <div className="border-t p-3">
          <Link
            href="/perfil"
            className="flex items-center gap-3 rounded-lg px-3 py-2 text-sm text-muted-foreground hover:bg-secondary"
          >
            <Settings className="h-4 w-4" />
            Configurações
          </Link>
        </div>
      )}
    </aside>
  );
}
