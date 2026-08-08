"use client";

import Link from "next/link";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Sparkles, BookOpen, Calculator, TrendingUp, Shield, Brain, Wallet, AlertTriangle } from "lucide-react";

const modules = [
  { icon: Calculator, title: "Como Funcionam as Odds", desc: "Entenda odds decimais, fracionárias e americanas. Aprenda a converter entre formatos e calcular probabilidades implícitas.", slug: "odds" },
  { icon: TrendingUp, title: "Probabilidade Implícita e Margem", desc: "Como as casas de apostas embutem sua margem (overround) e como removê-la para encontrar probabilidades justas.", slug: "implied-probability" },
  { icon: Brain, title: "Valor Esperado (EV)", desc: "O conceito mais importante em apostas: como identificar quando uma odd oferece valor real em relação à probabilidade estimada.", slug: "expected-value" },
  { icon: Shield, title: "Variância e Longo Prazo", desc: "Por que mesmo boas estratégias têm sequências de perdas e como o longo prazo nivela os resultados.", slug: "variance" },
  { icon: Wallet, title: "Gestão de Banca", desc: "Kelly Criterion, stake fixa vs percentual, stop-loss e como proteger seu capital contra a ruína.", slug: "bankroll-management" },
  { icon: AlertTriangle, title: "Vieses Cognitivos", desc: "Os principais erros psicológicos que afetam apostadores: viés de confirmação, falácia do apostador, excesso de confiança.", slug: "cognitive-biases" },
];

export default function EducationalPage() {
  return (
    <div className="min-h-screen bg-background">
      <nav className="border-b"><div className="max-w-7xl mx-auto flex h-16 items-center justify-between px-6"><Link href="/" className="flex items-center gap-2 font-bold text-xl"><Sparkles className="h-6 w-6 text-primary" />BetVision AI</Link><Link href="/login" className="text-sm text-muted-foreground hover:text-foreground">Entrar</Link></div></nav>

      <section className="max-w-7xl mx-auto px-6 py-20">
        <div className="text-center mb-16">
          <BookOpen className="h-12 w-12 mx-auto mb-4 text-primary" />
          <h1 className="text-4xl font-bold mb-4">Centro Educacional</h1>
          <p className="text-xl text-muted-foreground max-w-2xl mx-auto">Aprenda os fundamentos de probabilidade, estatística e gestão de risco para tomar decisões mais informadas.</p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {modules.map(m => (
            <Card key={m.slug} className="hover:shadow-lg transition-shadow">
              <CardHeader><m.icon className="h-8 w-8 text-primary mb-2" /><CardTitle>{m.title}</CardTitle></CardHeader>
              <CardContent><p className="text-muted-foreground">{m.desc}</p></CardContent>
            </Card>
          ))}
        </div>

        <div className="mt-16 p-8 rounded-2xl bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800">
          <h2 className="text-xl font-bold mb-4 flex items-center gap-2 text-amber-800 dark:text-amber-400"><AlertTriangle className="h-6 w-6" />Jogo Responsável</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-sm text-amber-700 dark:text-amber-300">
            <div className="space-y-3">
              <h3 className="font-semibold">Sinais de Alerta</h3>
              <ul className="list-disc pl-5 space-y-1">
                <li>Apostar mais do que pode perder</li>
                <li>Tentar recuperar perdas ("chasing losses")</li>
                <li>Mentir sobre hábitos de aposta</li>
                <li>Negligenciar responsabilidades</li>
                <li>Apostar com dinheiro destinado a contas</li>
              </ul>
            </div>
            <div className="space-y-3">
              <h3 className="font-semibold">Ferramentas de Controle</h3>
              <ul className="list-disc pl-5 space-y-1">
                <li>Defina limites de depósito diários</li>
                <li>Estabeleça um orçamento mensal para entretenimento</li>
                <li>Use o timer de sessão da plataforma</li>
                <li>Faça pausas regulares</li>
                <li>Nunca aposte sob influência de álcool ou emoções intensas</li>
              </ul>
            </div>
          </div>
          <div className="mt-6 p-4 rounded-lg bg-amber-100 dark:bg-amber-900/50">
            <p className="text-sm font-medium">📞 <strong>Precisa de ajuda?</strong> Entre em contato com canais de apoio:</p>
            <p className="text-xs mt-1">Brasil: CVV 188 | Internacional: GamCare, BeGambleAware</p>
          </div>
        </div>
      </section>
    </div>
  );
}
