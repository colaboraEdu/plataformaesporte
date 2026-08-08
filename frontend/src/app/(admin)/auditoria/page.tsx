"use client";

import { useQuery } from "@tanstack/react-query";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { ScrollText, User, Shield, Database, Activity } from "lucide-react";
import { API_BASE, getToken } from "@/lib/api";

const API = (e: string) => fetch(`${API_BASE}/api/v1${e}`, { headers: { Authorization: `Bearer ${getToken()}` } }).then(r => r.json());

const actionIcons: Record<string, typeof User> = {
  user_status_change: User, role_change: Shield, login: Activity,
  default: ScrollText,
};

export default function AuditPage() {
  const { data } = useQuery({ queryKey: ["audit"], queryFn: () => API("/admin/audit?limit=100") });

  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><ScrollText className="h-6 w-6 text-primary" />Trilha de Auditoria</h1><p className="text-muted-foreground">Registro completo de todas as ações no sistema</p></div>

      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        {[
          ["Ações Hoje", "12"], ["Usuários Ativos", "3"], ["Modelos Ativos", "2"], ["APIs Chamadas", "1.2k"],
        ].map(([l, v]) => (
          <Card key={l as string}><CardContent className="pt-6 text-center"><p className="text-2xl font-bold">{v}</p><p className="text-xs text-muted-foreground">{l}</p></CardContent></Card>
        ))}
      </div>

      <Card>
        <CardHeader><CardTitle>Registros de Auditoria</CardTitle></CardHeader>
        <CardContent className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead><tr className="border-b text-left text-xs text-muted-foreground uppercase"><th className="p-2">Data/Hora</th><th className="p-2">Usuário</th><th className="p-2">Ação</th><th className="p-2">Recurso</th><th className="p-2">IP</th></tr></thead>
            <tbody>
              {(data || []).map((log: Record<string,unknown>, i: number) => (
                <tr key={i} className="border-b hover:bg-secondary/50">
                  <td className="p-2 text-xs">{new Date(log.created_at as string).toLocaleString("pt-BR")}</td>
                  <td className="p-2 font-mono text-xs">{(log.user_id as string || "system").slice(0, 8)}</td>
                  <td className="p-2"><Badge variant="secondary" className="text-[10px]">{log.action as string}</Badge></td>
                  <td className="p-2 text-xs">{log.resource as string}/{log.resource_id ? (log.resource_id as string).slice(0, 8) : "—"}</td>
                  <td className="p-2 font-mono text-[10px]">{log.ip_address as string || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </CardContent>
      </Card>
    </div>
  );
}
