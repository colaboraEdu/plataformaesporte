"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Bell, BellOff, Plus, Trash2, CheckCheck } from "lucide-react";
import { API_BASE, getToken } from "@/lib/api";

interface AlertItem { id: string; name: string; trigger_type: string; is_active: boolean; }
interface NotifItem { id: string; title: string; body: string; is_read: boolean; created_at: string; }

const API = (endpoint: string, options: RequestInit = {}) =>
  fetch(`${API_BASE}/api/v1${endpoint}`, {
    ...options,
    headers: { "Content-Type": "application/json", Authorization: `Bearer ${getToken()}`, ...options.headers },
  }).then((r) => r.json());

export default function AlertsPage() {
  const qc = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [name, setName] = useState("");
  const [triggerType, setTriggerType] = useState("new_opportunity");

  const { data: alerts, isLoading: alertsLoading } = useQuery<AlertItem[]>({
    queryKey: ["alerts"], queryFn: () => API("/alerts"),
  });

  const { data: notifications, isLoading: notifLoading } = useQuery<NotifItem[]>({
    queryKey: ["notifications"], queryFn: () => API("/alerts/notifications?limit=30"),
  });

  const { data: unread } = useQuery<{unread_count: number}>({
    queryKey: ["unread"], queryFn: () => API("/alerts/notifications/unread-count"),
  });

  const createMutation = useMutation({
    mutationFn: () => API(`/alerts?name=${encodeURIComponent(name)}&trigger_type=${triggerType}`, { method: "POST" }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["alerts"] }); setShowForm(false); setName(""); },
  });

  const deleteAlert = useMutation({
    mutationFn: (id: string) => API(`/alerts/${id}`, { method: "DELETE" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alerts"] }),
  });

  const toggleAlert = useMutation({
    mutationFn: ({ id, active }: { id: string; active: boolean }) => API(`/alerts/${id}/toggle?active=${active}`, { method: "PUT" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["alerts"] }),
  });

  const markAllRead = useMutation({
    mutationFn: () => API("/alerts/notifications/read-all", { method: "PUT" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["notifications", "unread"] }),
  });

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2"><Bell className="h-6 w-6 text-primary" />Alertas</h1>
          <p className="text-muted-foreground">{unread?.unread_count || 0} não lidos</p>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" onClick={() => markAllRead.mutate()}><CheckCheck className="h-4 w-4" /> Marcar todos lidos</Button>
          <Button onClick={() => setShowForm(!showForm)}><Plus className="h-4 w-4" /> Novo Alerta</Button>
        </div>
      </div>

      {showForm && (
        <Card>
          <CardHeader><CardTitle>Novo Alerta</CardTitle></CardHeader>
          <CardContent className="space-y-4">
            <Input placeholder="Nome do alerta" value={name} onChange={(e) => setName(e.target.value)} />
            <select className="w-full rounded-lg border p-2" value={triggerType} onChange={(e) => setTriggerType(e.target.value)}>
              <option value="new_opportunity">Nova Oportunidade</option>
              <option value="odd_above">Odd Acima do Limite</option>
              <option value="odd_below">Odd Abaixo do Limite</option>
              <option value="odd_change">Mudança de Odd</option>
              <option value="match_start">Início de Partida</option>
            </select>
            <Button onClick={() => createMutation.mutate()} loading={createMutation.isPending}>Criar Alerta</Button>
          </CardContent>
        </Card>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 space-y-3">
          <h2 className="font-semibold">Notificações Recentes</h2>
          {notifLoading ? [...Array(5)].map((_, i) => <Skeleton key={i} className="h-16" />) :
            notifications?.map((n) => (
              <Card key={n.id} className={!n.is_read ? "border-primary/50 bg-primary/5" : ""}>
                <CardContent className="flex items-start gap-3 py-3">
                  <Bell className={`h-5 w-5 mt-0.5 ${!n.is_read ? "text-primary" : "text-muted-foreground"}`} />
                  <div className="flex-1">
                    <p className="font-medium text-sm">{n.title}</p>
                    <p className="text-xs text-muted-foreground">{n.body}</p>
                    <p className="text-[10px] text-muted-foreground mt-1">{new Date(n.created_at).toLocaleString("pt-BR")}</p>
                  </div>
                </CardContent>
              </Card>
            ))}
        </div>

        <div className="space-y-3">
          <h2 className="font-semibold">Seus Alertas</h2>
          {alertsLoading ? [...Array(3)].map((_, i) => <Skeleton key={i} className="h-16" />) :
            alerts?.map((a) => (
              <Card key={a.id}>
                <CardContent className="flex items-center gap-3 py-3">
                  <div className="flex-1 min-w-0">
                    <p className="font-medium text-sm truncate">{a.name}</p>
                    <Badge variant={a.is_active ? "success" : "secondary"} className="text-[10px]">{a.trigger_type}</Badge>
                  </div>
                  <Button variant="ghost" size="icon" onClick={() => toggleAlert.mutate({ id: a.id, active: !a.is_active })}>
                    {a.is_active ? <BellOff className="h-4 w-4" /> : <Bell className="h-4 w-4" />}
                  </Button>
                  <Button variant="ghost" size="icon" onClick={() => deleteAlert.mutate(a.id)}>
                    <Trash2 className="h-4 w-4 text-destructive" />
                  </Button>
                </CardContent>
              </Card>
            ))}
        </div>
      </div>
    </div>
  );
}
