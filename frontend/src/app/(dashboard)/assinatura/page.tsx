"use client";

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { CreditCard, Check, ArrowRight, Shield } from "lucide-react";
import { API_BASE, getToken } from "@/lib/api";
import { useRouter } from "next/navigation";

const API = (e: string, o: RequestInit = {}) => fetch(`${API_BASE}/api/v1${e}`, { ...o, headers: { "Content-Type": "application/json", Authorization: `Bearer ${getToken()}`, ...o.headers } }).then(r => r.json());

export default function SubscriptionPage() {
  const qc = useQueryClient();
  const router = useRouter();
  const { data: sub } = useQuery({ queryKey: ["subscription"], queryFn: () => API("/payments/subscription") });
  const { data: plans } = useQuery({ queryKey: ["plans"], queryFn: () => API("/payments/plans") });

  const upgrade = useMutation({
    mutationFn: (plan: string) => API(`/payments/confirm?plan=${plan}`, { method: "POST" }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["subscription"] }),
  });

  return (
    <div className="space-y-6 max-w-3xl">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><CreditCard className="h-6 w-6 text-primary" />Assinatura</h1><p className="text-muted-foreground">Gerencie seu plano e faturamento</p></div>

      <Card>
        <CardHeader><CardTitle>Plano Atual</CardTitle></CardHeader>
        <CardContent>
          <div className="flex items-center justify-between">
            <div><Badge variant="success" className="text-sm px-3 py-1">{sub?.plan_name || "Free"}</Badge>
              {sub?.expires_at && <p className="text-xs text-muted-foreground mt-1">Expira em {new Date(sub.expires_at).toLocaleDateString("pt-BR")}</p>}
            </div>
            <Button variant="outline" onClick={() => router.push("/planos")}>Mudar Plano <ArrowRight className="h-4 w-4" /></Button>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle>Planos Disponíveis</CardTitle></CardHeader>
        <CardContent>
          <div className="space-y-3">
            {(plans || []).map((p: Record<string,unknown>) => (
              <div key={p.slug as string} className="flex items-center justify-between p-4 rounded-xl border hover:border-primary/30 transition-colors">
                <div><p className="font-semibold">{p.name as string}</p><p className="text-sm text-muted-foreground">{p.description as string || ""}</p>
                  <p className="text-lg font-bold mt-1">R$ {(p.price_monthly as number).toFixed(2)}<span className="text-sm font-normal text-muted-foreground">/mês</span></p>
                </div>
                <Button onClick={() => upgrade.mutate(p.slug as string)} disabled={sub?.plan === p.slug} variant={sub?.plan === p.slug ? "secondary" : "default"}>
                  {sub?.plan === p.slug ? "Atual" : "Assinar"}
                </Button>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader><CardTitle className="flex items-center gap-2"><Shield className="h-5 w-5" />Recursos do Plano</CardTitle></CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 gap-2">
            {Object.entries(sub?.features || {}).map(([k, v]) => (
              <div key={k} className="flex items-center gap-2 text-sm"><Check className={`h-4 w-4 ${v ? "text-emerald-500" : "text-muted-foreground/30"}`} /><span className={v ? "" : "text-muted-foreground"}>{k.replace(/_/g, " ")}</span></div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
