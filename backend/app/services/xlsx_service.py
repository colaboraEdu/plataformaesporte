"""XLSX Export service (§33 — Relatórios e Exportações)."""

import io
from datetime import datetime, timezone
from typing import Optional

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter


class XLSXService:
    """Generate XLSX reports."""

    HEADER_FILL = PatternFill(start_color="2563EB", end_color="2563EB", fill_type="solid")
    HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
    POSITIVE_FONT = Font(color="16A34A", bold=True)
    NEGATIVE_FONT = Font(color="DC2626", bold=True)
    THIN_BORDER = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin"),
    )

    def export_opportunities(self, opportunities: list[dict]) -> bytes:
        """Export opportunities to XLSX."""
        wb = Workbook()
        ws = wb.active
        ws.title = "Oportunidades"

        headers = ["Rank", "Score", "Partida", "Competição", "Mercado", "Seleção",
                    "Melhor Odd", "Bookmaker", "Prob. Modelo", "Prob. Implícita",
                    "EV %", "Confiança", "Risco", "Qualidade Dados", "Explicação"]

        self._write_header(ws, headers)

        for i, opp in enumerate(opportunities):
            row = i + 2
            ws.cell(row=row, column=1, value=opp.get("rank", i+1))
            ws.cell(row=row, column=2, value=opp.get("betvision_score", opp.get("score", 0)))
            ws.cell(row=row, column=3, value=opp.get("match", f"{opp.get('home_team','')} vs {opp.get('away_team','')}"))
            ws.cell(row=row, column=4, value=opp.get("competition", ""))
            ws.cell(row=row, column=5, value=opp.get("market", ""))
            ws.cell(row=row, column=6, value=opp.get("selection", ""))
            ws.cell(row=row, column=7, value=opp.get("best_odd", opp.get("odd", 0)))
            ws.cell(row=row, column=8, value=opp.get("best_bookmaker", ""))
            ws.cell(row=row, column=9, value=opp.get("model_probability", 0))
            ws.cell(row=row, column=10, value=opp.get("implied_probability", 0))
            ev = opp.get("expected_value_pct", opp.get("ev", 0))
            cell = ws.cell(row=row, column=11, value=ev)
            if isinstance(ev, (int, float)):
                cell.font = self.POSITIVE_FONT if ev >= 0 else self.NEGATIVE_FONT
            ws.cell(row=row, column=12, value=opp.get("confidence", 0))
            ws.cell(row=row, column=13, value=opp.get("risk_level", opp.get("risk", "")))
            ws.cell(row=row, column=14, value=opp.get("data_quality_score", ""))
            ws.cell(row=row, column=15, value=opp.get("explanation", ""))

        self._auto_width(ws, len(headers))
        return self._save(wb)

    def export_backtest(self, backtest_data: dict) -> bytes:
        """Export backtest results to XLSX."""
        wb = Workbook()

        # Summary sheet
        ws = wb.active
        ws.title = "Resumo"
        results = backtest_data.get("results", {})
        summary = [
            ["Métrica", "Valor"],
            ["Total Entradas", results.get("total_entries", 0)],
            ["Acertos", results.get("wins", 0)],
            ["Erros", results.get("losses", 0)],
            ["Voids", results.get("voids", 0)],
            ["Hit Rate %", results.get("hit_rate", 0)],
            ["Lucro/Prejuízo", f"R$ {results.get('profit_loss', 0):.2f}"],
            ["ROI %", results.get("roi_pct", 0)],
            ["Yield %", results.get("yield_pct", 0)],
            ["Banca Final", f"R$ {results.get('final_bankroll', 0):.2f}"],
            ["Drawdown Máx %", results.get("max_drawdown_pct", 0)],
            ["Maior Sequência Perdas", results.get("max_losing_streak", 0)],
        ]
        for r, row_data in enumerate(summary, 1):
            for c, val in enumerate(row_data, 1):
                cell = ws.cell(row=r, column=c, value=val)
                if r == 1:
                    cell.fill = self.HEADER_FILL
                    cell.font = self.HEADER_FONT

        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 20

        return self._save(wb)

    def export_performance(self, performance: dict) -> bytes:
        """Export user performance to XLSX."""
        wb = Workbook()
        ws = wb.active
        ws.title = "Desempenho"

        summary = performance.get("summary", {})
        bankroll = performance.get("bankroll", {})

        headers = ["Métrica", "Valor"]
        self._write_header(ws, headers)

        data = [
            ["Total Apostas", summary.get("total_bets", 0)],
            ["Ganhas", summary.get("won", 0)],
            ["Perdidas", summary.get("lost", 0)],
            ["Pendentes", summary.get("pending", 0)],
            ["Hit Rate %", summary.get("hit_rate", 0)],
            ["Total Apostado", f"R$ {summary.get('total_staked', 0):.2f}"],
            ["Total Retornado", f"R$ {summary.get('total_returned', 0):.2f}"],
            ["ROI %", summary.get("roi_pct", 0)],
            ["Saldo Atual", f"R$ {bankroll.get('current_balance', 0):.2f}"],
            ["Total Depósitos", f"R$ {bankroll.get('total_deposits', 0):.2f}"],
            ["Total Retiradas", f"R$ {bankroll.get('total_withdrawals', 0):.2f}"],
        ]

        for i, (metric, value) in enumerate(data):
            ws.cell(row=i+2, column=1, value=metric)
            ws.cell(row=i+2, column=2, value=value)

        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 20

        return self._save(wb)

    def _write_header(self, ws, headers: list[str]):
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.fill = self.HEADER_FILL
            cell.font = self.HEADER_FONT
            cell.alignment = Alignment(horizontal="center")
            cell.border = self.THIN_BORDER

    def _auto_width(self, ws, max_col: int):
        for col in range(1, max_col + 1):
            ws.column_dimensions[get_column_letter(col)].width = 18

    def _save(self, wb: Workbook) -> bytes:
        output = io.BytesIO()
        wb.save(output)
        output.seek(0)
        return output.getvalue()
