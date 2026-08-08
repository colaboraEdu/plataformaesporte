"use client";

import React from "react";
import { useQuery } from "@tanstack/react-query";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Shield, Users, Swords, Trophy, Brain, ScrollText } from "lucide-react";
import { API_BASE, getToken } from "@/lib/api";

const API = (e: string) => fetch(`${API_BASE}/api/v1${e}`, { headers: { Authorization: `Bearer ${getToken()}` } }).then(r => r.json());

interface AdminDash { stats: { users: number; matches: number; competitions: number; models: number; active_subscriptions: number } }
interface AdminUser { id: string; full_name: string; username: string; email: string; is_active: boolean }
interface AuditEntry { action: string; created_at: string }

export default function AdminClient() {
  const { data: dash } = useQuery<AdminDash>({ queryKey: ["admin-dash"], queryFn: () => API("/admin/dashboard") });
  const { data: users } = useQuery<{users: AdminUser[]}>({ queryKey: ["admin-users"], queryFn: () => API("/admin/users?page_size=10") });
  const { data: audit } = useQuery<AuditEntry[]>({ queryKey: ["admin-audit"], queryFn: () => API("/admin/audit?limit=10") });

  const stats = [
    { Icon: Users, label: "Usuários", value: dash?.stats?.users },
    { Icon: Swords, label: "Partidas", value: dash?.stats?.matches },
    { Icon: Trophy, label: "Competições", value: dash?.stats?.competitions },
    { Icon: Brain, label: "Modelos", value: dash?.stats?.models },
    { Icon: ScrollText, label: "Ativos", value: dash?.stats?.active_subscriptions },
  ];

  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><Shield className="h-6 w-6 text-primary" />Painel Administrativo</h1><p className="text-muted-foreground">Gerenciamento do sistema</p></div>

      <div className="grid grid-cols-2 sm:grid-cols-5 gap-4">
        {stats.map(({ Icon, label, value }) => (
          <Card key={label}><CardContent className="pt-6 text-center">
            <Icon className="h-5 w-5 mx-auto mb-2 text-muted-foreground" />
            <p className="text-2xl font-bold">{value || 0}</p>
            <p className="text-xs text-muted-foreground">{label}</p>
          </CardContent></Card>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card><div className="p-6"><h3 className="font-semibold mb-3">Usuários Recentes</h3>
          <div className="space-y-2">
            {(users?.users || []).map(u => (
              <div key={u.id} className="flex items-center justify-between py-2 border-b last:border-0">
                <div><p className="font-medium text-sm">{u.full_name || u.username}</p><p className="text-xs text-muted-foreground">{u.email}</p></div>
                <Badge variant={u.is_active ? "success" : "secondary"}>{u.is_active ? "Ativo" : "Inativo"}</Badge>
              </div>
            ))}
          </div></div></Card>

        <Card><div className="p-6"><h3 className="font-semibold mb-3">Auditoria Recente</h3>
          <div className="space-y-2">
            {(audit || []).map((l, i) => (
              <div key={i} className="flex items-center justify-between py-2 border-b last:border-0 text-sm">
                <span className="font-mono text-xs">{l.action}</span>
                <span className="text-muted-foreground text-xs">{new Date(l.created_at).toLocaleString("pt-BR")}</span>
              </div>
            ))}
          </div></div></Card>
      </div>
    </div>
  );
}
