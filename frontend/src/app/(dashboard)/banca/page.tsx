"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Wallet, Plus, Minus, TrendingUp, TrendingDown, DollarSign } from "lucide-react";
import { API_BASE, getToken } from "@/lib/api";

const API = (e: string, o: RequestInit = {}) =>
  fetch(`${API_BASE}/api/v1${e}`, { ...o, headers: { "Content-Type": "application/json", Authorization: `Bearer ${getToken()}`, ...o.headers } }).then(r => r.json());

export default function BankrollPage() {
  const qc = useQueryClient();
  const [amount, setAmount] = useState("");
  const [desc, setDesc] = useState("");

  const { data, isLoading } = useQuery({ queryKey: ["bankroll"], queryFn: () => API("/premium/bankroll") });

  const deposit = useMutation({
    mutationFn: (type: string) => API(`/premium/bankroll/transaction?type=${type}&amount=${amount}&description=${encodeURIComponent(desc || type)}`, { method: "POST" }),
    onSuccess: () => { qc.invalidateQueries({ queryKey: ["bankroll"] }); setAmount(""); setDesc(""); },
  });

  if (isLoading) return <div className="animate-pulse space-y-4">{[...Array(3)].map((_,i) => <div key={i} className="h-24 bg-muted rounded-xl" />)}</div>;

  const br = data || {};
  const profit = (br.total_profit || 0) - (br.total_loss || 0);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div><h1 className="text-2xl font-bold flex items-center gap-2"><Wallet className="h-6 w-6 text-primary" />Gestão de Banca</h1><p className="text-muted-foreground">Controle financeiro e registro de apostas</p></div>
      </div>

      {/* Balance Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[
          ["Saldo Atual", `R$ ${(br.current_balance || 0).toFixed(2)}`, "text-primary"],
          ["Lucro/Prejuízo", `R$ ${profit.toFixed(2)}`, profit >= 0 ? "text-emerald-600" : "text-red-600"],
          ["Total Apostas", br.total_bets || 0, ""],
          ["ROI", br.roi_pct != null ? `${br.roi_pct >= 0 ? "+" : ""}${br.roi_pct.toFixed(1)}%` : "N/A", (br.roi_pct || 0) >= 0 ? "text-emerald-600" : "text-red-600"],
        ].map(([label, value, color]) => (
          <Card key={label as string}>
            <CardContent className="pt-6"><p className="text-sm text-muted-foreground">{label}</p><p className={`text-2xl font-bold mt-1 ${color}`}>{value}</p></CardContent>
          </Card>
        ))}
      </div>

      {/* Deposit/Withdraw */}
      <Card>
        <CardHeader><CardTitle>Depósito / Retirada</CardTitle></CardHeader>
        <CardContent className="flex gap-3">
          <Input type="number" placeholder="Valor" value={amount} onChange={e => setAmount(e.target.value)} className="w-40" />
          <Input placeholder="Descrição (opcional)" value={desc} onChange={e => setDesc(e.target.value)} className="flex-1" />
          <Button onClick={() => deposit.mutate("deposit")} disabled={!amount}><Plus className="h-4 w-4" /> Depósito</Button>
          <Button variant="outline" onClick={() => deposit.mutate("withdrawal")} disabled={!amount}><Minus className="h-4 w-4" /> Retirada</Button>
        </CardContent>
      </Card>

      {/* Recent Transactions */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div>
          <h2 className="font-semibold mb-3">Transações Recentes</h2>
          <div className="space-y-2">
            {(br.recent_transactions || []).map((t: Record<string,unknown>) => (
              <Card key={t.id as string}><CardContent className="flex items-center justify-between py-3">
                <div><p className="font-medium text-sm capitalize">{t.type as string}</p><p className="text-xs text-muted-foreground">{t.description as string}</p></div>
                <p className={`font-mono font-bold ${(t.amount as number) >= 0 ? "text-emerald-600" : "text-red-600"}`}>R$ {(t.amount as number).toFixed(2)}</p>
              </CardContent></Card>
            ))}
            {!(br.recent_transactions || []).length && <p className="text-sm text-muted-foreground text-center py-4">Nenhuma transação</p>}
          </div>
        </div>
        <div>
          <h2 className="font-semibold mb-3">Apostas Recentes</h2>
          <div className="space-y-2">
            {(br.recent_bets || []).map((b: Record<string,unknown>) => (
              <Card key={b.id as string}><CardContent className="flex items-center justify-between py-3">
                <div><p className="font-medium text-sm">Odd {b.odd as number} • R$ {b.stake as number}</p><p className="text-xs text-muted-foreground">{b.notes as string || b.category as string || "—"}</p></div>
                <Badge variant={b.status === "won" ? "success" : b.status === "lost" ? "destructive" : "secondary"}>{(b.status as string) === "won" ? "✅ Ganhou" : (b.status as string) === "lost" ? "❌ Perdeu" : "⏳ Pendente"}</Badge>
              </CardContent></Card>
            ))}
            {!(br.recent_bets || []).length && <p className="text-sm text-muted-foreground text-center py-4">Nenhuma aposta registrada</p>}
          </div>
        </div>
      </div>
    </div>
  );
}
