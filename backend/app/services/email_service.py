"""Email service for notifications, password reset, and alerts."""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional

from app.core.config import get_settings

settings = get_settings()


class EmailService:
    """Send transactional emails."""

    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.from_email = settings.EMAIL_FROM
        self.username = settings.SMTP_USER
        self.password = settings.SMTP_PASSWORD

    def _send(self, to: str, subject: str, html: str) -> bool:
        """Send an email. Returns True on success."""
        if settings.ENVIRONMENT == "development":
            print(f"[EMAIL] To: {to} | Subject: {subject}")
            return True

        try:
            msg = MIMEMultipart("alternative")
            msg["From"] = self.from_email
            msg["To"] = to
            msg["Subject"] = subject
            msg.attach(MIMEText(html, "html", "utf-8"))

            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                if self.username and self.password:
                    server.starttls()
                    server.login(self.username, self.password)
                server.sendmail(self.from_email, to, msg.as_string())
            return True
        except Exception as e:
            print(f"[EMAIL ERROR] {e}")
            return False

    def send_welcome(self, to: str, name: str) -> bool:
        html = f"""
        <div style="max-width:600px;margin:0 auto;font-family:Arial,sans-serif">
          <div style="background:#2563eb;padding:24px;text-align:center">
            <h1 style="color:white;margin:0">Bem-vindo ao BetVision AI!</h1>
          </div>
          <div style="padding:24px;background:#fff">
            <p>Olá <strong>{name}</strong>,</p>
            <p>Sua conta foi criada com sucesso. Comece a explorar análises estatísticas, probabilidades e oportunidades de valor.</p>
            <a href="http://localhost:3100/dashboard" style="display:inline-block;background:#2563eb;color:white;padding:12px 24px;text-decoration:none;border-radius:8px;margin:16px 0">Acessar Dashboard</a>
            <p style="color:#666;font-size:12px">Probabilidades não garantem resultados. Aposte com responsabilidade.</p>
          </div>
        </div>
        """
        return self._send(to, "Bem-vindo ao BetVision AI! 🎉", html)

    def send_password_reset(self, to: str, reset_link: str) -> bool:
        html = f"""
        <div style="max-width:600px;margin:0 auto;font-family:Arial,sans-serif">
          <div style="background:#2563eb;padding:24px;text-align:center">
            <h1 style="color:white;margin:0">Redefinição de Senha</h1>
          </div>
          <div style="padding:24px;background:#fff">
            <p>Você solicitou a redefinição de senha da sua conta BetVision AI.</p>
            <a href="{reset_link}" style="display:inline-block;background:#2563eb;color:white;padding:12px 24px;text-decoration:none;border-radius:8px;margin:16px 0">Redefinir Senha</a>
            <p style="color:#666;font-size:12px">Se você não solicitou esta alteração, ignore este email.</p>
          </div>
        </div>
        """
        return self._send(to, "Redefinição de Senha — BetVision AI", html)

    def send_alert_notification(self, to: str, alert_name: str, details: str) -> bool:
        html = f"""
        <div style="max-width:600px;margin:0 auto;font-family:Arial,sans-serif">
          <div style="background:#f59e0b;padding:24px;text-align:center">
            <h1 style="color:white;margin:0">🔔 Alerta: {alert_name}</h1>
          </div>
          <div style="padding:24px;background:#fff">
            <p>{details}</p>
            <a href="http://localhost:3100/alertas" style="display:inline-block;background:#2563eb;color:white;padding:12px 24px;text-decoration:none;border-radius:8px;margin:16px 0">Ver Alertas</a>
            <p style="color:#666;font-size:12px">Você recebeu este alerta porque configurou notificações por email.</p>
          </div>
        </div>
        """
        return self._send(to, f"🔔 {alert_name} — BetVision AI", html)

    def send_weekly_report(self, to: str, name: str, summary: dict) -> bool:
        html = f"""
        <div style="max-width:600px;margin:0 auto;font-family:Arial,sans-serif">
          <div style="background:#2563eb;padding:24px;text-align:center">
            <h1 style="color:white;margin:0">Seu Resumo Semanal</h1>
          </div>
          <div style="padding:24px;background:#fff">
            <p>Olá <strong>{name}</strong>, aqui está seu resumo da semana:</p>
            <table style="width:100%;border-collapse:collapse;margin:16px 0">
              <tr><td style="padding:8px;border-bottom:1px solid #eee">Apostas</td><td style="font-weight:bold">{summary.get('bets', 0)}</td></tr>
              <tr><td style="padding:8px;border-bottom:1px solid #eee">Acertos</td><td style="font-weight:bold">{summary.get('wins', 0)}</td></tr>
              <tr><td style="padding:8px;border-bottom:1px solid #eee">ROI</td><td style="font-weight:bold;color:{'#16a34a' if summary.get('roi', 0) >= 0 else '#dc2626'}">{summary.get('roi', 0):+.1f}%</td></tr>
            </table>
            <a href="http://localhost:3100/dashboard" style="display:inline-block;background:#2563eb;color:white;padding:12px 24px;text-decoration:none;border-radius:8px">Ver Dashboard</a>
          </div>
        </div>
        """
        return self._send(to, "Resumo Semanal — BetVision AI", html)
