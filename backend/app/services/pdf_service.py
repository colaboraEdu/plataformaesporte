"""PDF Report generation using HTML-to-PDF (weasyprint-compatible)."""

import io
from datetime import datetime, timezone
from typing import Optional

from jinja2 import Template


REPORT_TEMPLATE = """
<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<style>
  body { font-family: 'Helvetica', Arial, sans-serif; margin: 40px; color: #1a1a2e; }
  .header { border-bottom: 3px solid #2563eb; padding-bottom: 16px; margin-bottom: 24px; }
  .header h1 { color: #2563eb; margin: 0; font-size: 24px; }
  .header p { color: #666; margin: 4px 0 0; font-size: 12px; }
  .section { margin-bottom: 24px; }
  .section h2 { color: #2563eb; font-size: 18px; border-bottom: 1px solid #e5e7eb; padding-bottom: 8px; }
  table { width: 100%; border-collapse: collapse; margin: 12px 0; }
  th { background: #f8fafc; text-align: left; padding: 8px 12px; font-size: 11px; text-transform: uppercase; color: #64748b; }
  td { padding: 8px 12px; border-bottom: 1px solid #f1f5f9; font-size: 13px; }
  .metric { display: inline-block; padding: 12px 20px; margin: 8px; background: #f8fafc; border-radius: 8px; text-align: center; }
  .metric .value { font-size: 28px; font-weight: bold; color: #2563eb; }
  .metric .label { font-size: 11px; color: #64748b; text-transform: uppercase; }
  .positive { color: #16a34a; }
  .negative { color: #dc2626; }
  .footer { margin-top: 40px; padding-top: 16px; border-top: 1px solid #e5e7eb; font-size: 10px; color: #999; text-align: center; }
  .disclaimer { background: #fef3c7; padding: 12px; border-radius: 6px; font-size: 11px; color: #92400e; margin-top: 16px; }
</style>
</head>
<body>
<div class="header">
  <h1>BetVision AI — {{ report_title }}</h1>
  <p>Gerado em {{ generated_at }} | Plataforma de Inteligência Esportiva</p>
</div>

<div class="section">
  <h2>Resumo</h2>
  <div>
    {% for metric in metrics %}
    <div class="metric">
      <div class="value">{{ metric.value }}</div>
      <div class="label">{{ metric.label }}</div>
    </div>
    {% endfor %}
  </div>
</div>

{% if opportunities %}
<div class="section">
  <h2>Melhores Oportunidades</h2>
  <table>
    <tr><th>#</th><th>Partida</th><th>Mercado</th><th>Seleção</th><th>Odd</th><th>Score</th><th>EV</th></tr>
    {% for o in opportunities %}
    <tr>
      <td>{{ o.rank }}</td><td>{{ o.match }}</td><td>{{ o.market }}</td>
      <td>{{ o.selection }}</td><td>{{ o.odd }}</td>
      <td>{{ o.score }}</td>
      <td class="{{ 'positive' if o.ev > 0 else 'negative' }}">{{ o.ev }}%</td>
    </tr>
    {% endfor %}
  </table>
</div>
{% endif %}

{% if backtest %}
<div class="section">
  <h2>Resultados do Backtest</h2>
  <div>
    {% for m in backtest.metrics %}
    <div class="metric"><div class="value">{{ m.value }}</div><div class="label">{{ m.label }}</div></div>
    {% endfor %}
  </div>
</div>
{% endif %}

<div class="disclaimer">
  ⚠️ <strong>Aviso Importante:</strong> Este relatório contém análises baseadas em modelos estatísticos. Probabilidades não garantem resultados. Desempenho passado não garante desempenho futuro. Aposte com responsabilidade.
</div>

<div class="footer">
  BetVision AI © {{ year }} | Todos os direitos reservados | betvision.ai
</div>
</body>
</html>
"""


class PDFService:
    """Generate PDF reports from data."""

    def generate_opportunity_report(
        self,
        opportunities: list[dict],
        metrics: list[dict],
    ) -> bytes:
        """Generate an opportunities report as HTML (PDF-ready)."""
        template = Template(REPORT_TEMPLATE)
        html = template.render(
            report_title="Relatório de Oportunidades",
            generated_at=datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M"),
            year=datetime.now(timezone.utc).year,
            metrics=metrics,
            opportunities=opportunities[:20],
            backtest=None,
        )
        return html.encode("utf-8")

    def generate_backtest_report(
        self,
        strategy_name: str,
        backtest_metrics: list[dict],
        opportunities: list[dict],
    ) -> bytes:
        """Generate a backtest report as HTML."""
        template = Template(REPORT_TEMPLATE)
        html = template.render(
            report_title=f"Backtest: {strategy_name}",
            generated_at=datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M"),
            year=datetime.now(timezone.utc).year,
            metrics=[],
            opportunities=opportunities[:10],
            backtest={
                "strategy": strategy_name,
                "metrics": backtest_metrics,
            },
        )
        return html.encode("utf-8")

    def generate_performance_report(
        self,
        user_name: str,
        performance_data: dict,
    ) -> bytes:
        """Generate a user performance report."""
        metrics = [
            {"label": "Total de Apostas", "value": str(performance_data.get("total_bets", 0))},
            {"label": "Taxa de Acerto", "value": f"{performance_data.get('hit_rate', 0)}%"},
            {"label": "ROI", "value": f"{performance_data.get('roi_pct', 0):+.1f}%"},
            {"label": "Lucro/Prejuízo", "value": f"R$ {performance_data.get('profit_loss', 0):.2f}"},
        ]

        template = Template(REPORT_TEMPLATE)
        html = template.render(
            report_title=f"Relatório de Desempenho — {user_name}",
            generated_at=datetime.now(timezone.utc).strftime("%d/%m/%Y %H:%M"),
            year=datetime.now(timezone.utc).year,
            metrics=metrics,
            opportunities=[],
            backtest=None,
        )
        return html.encode("utf-8")
