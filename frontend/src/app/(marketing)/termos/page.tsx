import Link from "next/link";
import { Sparkles } from "lucide-react";

export default function TermsPage() {
  return (
    <div className="min-h-screen bg-background">
      <nav className="border-b"><div className="max-w-7xl mx-auto flex h-16 items-center justify-between px-6"><Link href="/" className="flex items-center gap-2 font-bold text-xl"><Sparkles className="h-6 w-6 text-primary" />BetVision AI</Link></div></nav>
      <div className="max-w-3xl mx-auto px-6 py-16 prose dark:prose-invert">
        <h1>Termos de Uso</h1>
        <p className="text-sm text-muted-foreground">Última atualização: 3 de Agosto de 2026</p>

        <h2>1. Aceitação dos Termos</h2>
        <p>Ao acessar a plataforma BetVision AI, você concorda com estes Termos de Uso. Se não concordar, não utilize a plataforma.</p>

        <h2>2. Natureza do Serviço</h2>
        <p>A BetVision AI é uma <strong>plataforma de análise e inteligência esportiva</strong>. Não operamos como casa de apostas, não recebemos depósitos para jogos, não custodiamos saldo de apostas e não intermediaremos transações financeiras relacionadas a jogos de azar.</p>
        <p>Todas as análises, probabilidades e recomendações são <strong>estimativas baseadas em modelos estatísticos e de machine learning</strong>. Nenhuma previsão constitui garantia de resultado.</p>

        <h2>3. Isenção de Responsabilidade</h2>
        <p>O usuário reconhece que:</p>
        <ul><li>Probabilidades não garantem resultados</li><li>Desempenho passado não garante desempenho futuro</li><li>Apostas esportivas envolvem risco financeiro</li><li>O usuário é o único responsável por suas decisões</li></ul>

        <h2>4. Uso Proibido</h2>
        <p>É proibido utilizar a plataforma para atividades ilegais, fraude, manipulação de resultados ou qualquer violação das leis aplicáveis.</p>

        <h2>5. Privacidade e LGPD</h2>
        <p>Seus dados são tratados conforme nossa Política de Privacidade e a Lei Geral de Proteção de Dados (LGPD).</p>

        <h2>6. Menores de Idade</h2>
        <p>A plataforma é destinada exclusivamente a maiores de 18 anos.</p>

        <h2>7. Modificações</h2>
        <p>Reservamo-nos o direito de modificar estes termos a qualquer momento. Alterações serão comunicadas pela plataforma.</p>
      </div>
    </div>
  );
}
