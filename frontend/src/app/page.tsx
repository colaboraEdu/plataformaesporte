import Link from "next/link";
import { Sparkles, TrendingUp, BarChart3, Shield, Target, ArrowRight, Brain, Zap } from "lucide-react";

const features = [
  {
    icon: Brain,
    title: "Modelos Estatísticos",
    desc: "Poisson, Elo Rating e Machine Learning para estimar probabilidades com precisão.",
  },
  {
    icon: Target,
    title: "Valor Esperado",
    desc: "Identifique apostas com EV positivo. Compare probabilidades do modelo com odds reais.",
  },
  {
    icon: BarChart3,
    title: "Backtesting",
    desc: "Teste suas estratégias com dados históricos. ROI, Yield, Drawdown e muito mais.",
  },
  {
    icon: TrendingUp,
    title: "Gestão de Banca",
    desc: "Kelly Criterion, stop-loss e controle de exposição para gestão profissional de risco.",
  },
  {
    icon: Zap,
    title: "Alertas Inteligentes",
    desc: "Notificações em tempo real sobre odds, escalações e oportunidades de valor.",
  },
  {
    icon: Shield,
    title: "Transparência Total",
    desc: "Toda previsão vem com explicação dos fatores que influenciaram o resultado.",
  },
];

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background">
      {/* Navigation */}
      <nav className="sticky top-0 z-50 border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="max-w-7xl mx-auto flex h-16 items-center justify-between px-6">
          <Link href="/" className="flex items-center gap-2 font-bold text-xl">
            <Sparkles className="h-6 w-6 text-primary" />
            BetVision AI
          </Link>
          <div className="flex items-center gap-4">
            <Link href="/login" className="text-sm font-medium text-muted-foreground hover:text-foreground transition-colors">
              Entrar
            </Link>
            <Link
              href="/cadastro"
              className="inline-flex items-center px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-semibold hover:opacity-90 transition-opacity"
            >
              Começar Grátis
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="relative overflow-hidden">
        <div className="absolute inset-0 bg-gradient-to-br from-primary/5 via-transparent to-primary/10" />
        <div className="relative max-w-7xl mx-auto px-6 py-24 sm:py-32 lg:py-40">
          <div className="max-w-3xl mx-auto text-center space-y-8">
            {/* Badge */}
            <div className="inline-flex items-center px-4 py-1.5 rounded-full border bg-secondary/50 text-sm font-medium text-muted-foreground">
              <span className="w-2 h-2 rounded-full bg-emerald-500 mr-2 animate-pulse" />
              MVP disponível para testes
            </div>

            <h1 className="text-5xl sm:text-6xl lg:text-7xl font-bold tracking-tight leading-tight">
              Transformamos{" "}
              <span className="text-primary">dados</span> em{" "}
              <span className="text-primary">decisões</span>
            </h1>

            <p className="text-xl sm:text-2xl text-muted-foreground leading-relaxed max-w-2xl mx-auto">
              Plataforma premium de inteligência esportiva. Análise probabilística
              avançada, machine learning e transparência total para apostas de valor.
            </p>

            <div className="flex flex-wrap items-center justify-center gap-4 pt-4">
              <Link
                href="/cadastro"
                className="inline-flex items-center gap-2 px-8 py-4 rounded-xl bg-primary text-primary-foreground font-bold text-lg hover:opacity-90 transition-opacity shadow-lg shadow-primary/25"
              >
                Começar Gratuitamente <ArrowRight className="h-5 w-5" />
              </Link>
              <Link
                href="/login"
                className="inline-flex items-center gap-2 px-8 py-4 rounded-xl border-2 font-bold text-lg hover:bg-secondary transition-colors"
              >
                Ver Demonstração
              </Link>
            </div>

            <p className="text-sm text-muted-foreground">
              Sem cartão de crédito • Acesso gratuito a análises básicas
            </p>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="max-w-7xl mx-auto px-6 py-24">
        <div className="text-center mb-16">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Tudo que você precisa para{" "}
            <span className="text-primary">analisar</span>
          </h2>
          <p className="text-lg text-muted-foreground max-w-2xl mx-auto">
            Combinamos modelos estatísticos clássicos com machine learning moderno
            para entregar análises transparentes e acionáveis.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map((feature) => (
            <div
              key={feature.title}
              className="group p-8 rounded-2xl border bg-card hover:shadow-lg hover:border-primary/20 transition-all duration-300"
            >
              <div className="w-12 h-12 rounded-xl bg-primary/10 flex items-center justify-center mb-5 group-hover:bg-primary/20 transition-colors">
                <feature.icon className="h-6 w-6 text-primary" />
              </div>
              <h3 className="font-bold text-lg mb-2">{feature.title}</h3>
              <p className="text-muted-foreground leading-relaxed">{feature.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="max-w-7xl mx-auto px-6 py-24">
        <div className="rounded-3xl bg-gradient-to-r from-primary to-primary/80 p-12 sm:p-16 text-center text-primary-foreground">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Pronto para transformar sua análise?
          </h2>
          <p className="text-lg opacity-90 mb-8 max-w-xl mx-auto">
            Comece gratuitamente e tenha acesso a análises estatísticas, probabilidades
            e identificação de valor esperado.
          </p>
          <Link
            href="/cadastro"
            className="inline-flex items-center gap-2 px-8 py-4 rounded-xl bg-white text-primary font-bold text-lg hover:opacity-95 transition-opacity shadow-lg"
          >
            Criar Conta Gratuita <ArrowRight className="h-5 w-5" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t py-12">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
            <Link href="/" className="flex items-center gap-2 font-bold text-lg">
              <Sparkles className="h-5 w-5 text-primary" />
              BetVision AI
            </Link>
            <div className="flex items-center gap-6 text-sm text-muted-foreground">
              <span>Termos de Uso</span>
              <span>Privacidade</span>
              <span>Jogo Responsável</span>
            </div>
          </div>
          <div className="mt-8 text-center text-xs text-muted-foreground space-y-2">
            <p>
              <strong>Aviso Importante:</strong> Esta plataforma é uma ferramenta analítica de
              apoio à decisão. Não operamos como casa de apostas. Probabilidades não garantem
              resultados. Apostas envolvem risco financeiro.
            </p>
            <p>© 2026 BetVision AI. Todos os direitos reservados.</p>
          </div>
        </div>
      </footer>
    </div>
  );
}
