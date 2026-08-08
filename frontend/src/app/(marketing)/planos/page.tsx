"use client";

import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Sparkles, Check, ArrowRight } from "lucide-react";

const plans = [
  { name: "Free", price: "Grátis", period: "", features: ["5 favoritos", "2 estratégias", "3 alertas", "Análises básicas", "1 backtest/dia"], cta: "Começar Grátis", slug: "free", highlight: false },
  { name: "Premium Mensal", price: "R$ 49,90", period: "/mês", features: ["100 favoritos", "50 estratégias", "50 alertas", "Filtros avançados", "EV e Score completos", "Comparador de odds", "Backtesting ilimitado", "Gestão de banca", "Hermes Agent", "API access", "Exportações"], cta: "Assinar Premium", slug: "premium-monthly", highlight: true },
  { name: "Premium Anual", price: "R$ 39,90", period: "/mês", extra: "R$ 478,80/ano", features: ["Tudo do Premium +", "200 favoritos", "100 estratégias", "Desconto de 20%"], cta: "Assinar Anual", slug: "premium-yearly", highlight: false },
  { name: "Enterprise", price: "R$ 199,90", period: "/mês", features: ["Tudo ilimitado", "Suporte prioritário", "API dedicada", "White label", "Consultoria"], cta: "Falar com Vendas", slug: "enterprise", highlight: false },
];

export default function PlansPage() {
  return (
    <div className="min-h-screen bg-background">
      <nav className="border-b"><div className="max-w-7xl mx-auto flex h-16 items-center justify-between px-6"><Link href="/" className="flex items-center gap-2 font-bold text-xl"><Sparkles className="h-6 w-6 text-primary" />BetVision AI</Link><Link href="/login" className="text-sm text-muted-foreground hover:text-foreground">Entrar</Link></div></nav>

      <section className="max-w-7xl mx-auto px-6 py-20 text-center">
        <h1 className="text-4xl sm:text-5xl font-bold mb-4">Planos e Preços</h1>
        <p className="text-xl text-muted-foreground max-w-2xl mx-auto mb-12">Escolha o plano ideal para seu nível de análise</p>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {plans.map(plan => (
            <Card key={plan.slug} className={`relative ${plan.highlight ? "border-primary ring-2 ring-primary/20 shadow-lg scale-105" : ""}`}>
              {plan.highlight && <Badge className="absolute -top-3 left-1/2 -translate-x-1/2 bg-primary">Mais Popular</Badge>}
              <CardHeader><CardTitle>{plan.name}</CardTitle><CardDescription><span className="text-3xl font-bold">{plan.price}</span>{plan.period}{plan.extra && <p className="text-xs text-muted-foreground mt-1">{plan.extra}</p>}</CardDescription></CardHeader>
              <CardContent className="space-y-4">
                <ul className="space-y-2 text-sm">
                  {plan.features.map(f => <li key={f} className="flex items-center gap-2"><Check className="h-4 w-4 text-emerald-500 flex-shrink-0" />{f}</li>)}
                </ul>
                <Link href={plan.slug === "enterprise" ? "mailto:contato@betvision.ai" : "/cadastro"} className="block"><Button className="w-full" variant={plan.highlight ? "default" : "outline"}>{plan.cta}<ArrowRight className="h-4 w-4" /></Button></Link>
              </CardContent>
            </Card>
          ))}
        </div>
      </section>
    </div>
  );
}
