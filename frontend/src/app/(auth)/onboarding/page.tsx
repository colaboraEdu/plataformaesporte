"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Sparkles, Target, TrendingUp, BarChart3, Bell, ArrowRight, Check } from "lucide-react";

const steps = [
  { title: "Bem-vindo ao BetVision AI!", desc: "Sua plataforma de inteligência esportiva. Vamos configurar sua experiência em 3 passos rápidos.", icon: Sparkles },
  { title: "Seus Campeonatos Favoritos", desc: "Selecione as ligas que você mais acompanha para personalizar suas análises.", icon: Trophy },
  { title: "Seu Perfil de Análise", desc: "Como você prefere usar a plataforma?", icon: Target },
];

import { Trophy } from "lucide-react";

const leagues = ["Brasileirão Série A", "Premier League", "La Liga", "Serie A", "Bundesliga", "Ligue 1", "Libertadores", "Champions League"];
const profiles = [
  { id: "recreational", label: "Apostador Recreativo", desc: "Análises simples e diretas" },
  { id: "professional", label: "Apostador Profissional", desc: "Métricas avançadas e backtesting" },
  { id: "analyst", label: "Analista / Conteúdo", desc: "Foco em dados e explicações" },
];

export default function OnboardingPage() {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [selectedLeagues, setSelectedLeagues] = useState<string[]>([]);
  const [profile, setProfile] = useState("");

  const finish = () => { router.push("/dashboard"); };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-background via-background to-primary/5 p-4">
      <div className="w-full max-w-lg space-y-6">
        <div className="flex justify-center gap-1 mb-8">
          {steps.map((_, i) => <div key={i} className={`h-1.5 w-16 rounded-full ${i <= step ? "bg-primary" : "bg-muted"}`} />)}
        </div>

        {step === 0 && (
          <Card className="text-center">
            <CardHeader><Sparkles className="h-12 w-12 mx-auto text-primary mb-2" /><CardTitle className="text-2xl">{steps[0].title}</CardTitle></CardHeader>
            <CardContent className="space-y-4"><p className="text-muted-foreground">{steps[0].desc}</p><Button onClick={() => setStep(1)} className="w-full">Começar <ArrowRight className="h-4 w-4" /></Button></CardContent>
          </Card>
        )}

        {step === 1 && (
          <Card>
            <CardHeader><CardTitle>{steps[1].title}</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-2">
                {leagues.map(l => (
                  <button key={l} onClick={() => setSelectedLeagues(prev => prev.includes(l) ? prev.filter(x => x !== l) : [...prev, l])}
                    className={`flex items-center gap-2 p-3 rounded-lg border text-sm text-left transition-colors ${selectedLeagues.includes(l) ? "border-primary bg-primary/10" : "hover:bg-secondary"}`}>
                    {selectedLeagues.includes(l) && <Check className="h-4 w-4 text-primary flex-shrink-0" />}<span className={selectedLeagues.includes(l) ? "" : "ml-6"}>{l}</span></button>
                ))}
              </div>
              <div className="flex gap-2"><Button variant="outline" onClick={() => setStep(0)}>Voltar</Button><Button onClick={() => setStep(2)} className="flex-1">Continuar</Button></div>
            </CardContent>
          </Card>
        )}

        {step === 2 && (
          <Card>
            <CardHeader><CardTitle>{steps[2].title}</CardTitle></CardHeader>
            <CardContent className="space-y-4">
              {profiles.map(p => (
                <button key={p.id} onClick={() => setProfile(p.id)}
                  className={`w-full flex items-start gap-3 p-4 rounded-lg border text-left transition-colors ${profile === p.id ? "border-primary bg-primary/10" : "hover:bg-secondary"}`}>
                  <div><p className="font-medium">{p.label}</p><p className="text-sm text-muted-foreground">{p.desc}</p></div>
                </button>
              ))}
              <div className="flex gap-2"><Button variant="outline" onClick={() => setStep(1)}>Voltar</Button><Button onClick={finish} className="flex-1">Começar a Usar <ArrowRight className="h-4 w-4" /></Button></div>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
