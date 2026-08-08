"use client";

import { useState } from "react";
import { useAuthStore } from "@/stores/auth-store";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { User, Shield, Bell, Moon, Sun, Globe, LogOut, AlertTriangle } from "lucide-react";
import { useTheme } from "next-themes";
import { useRouter } from "next/navigation";

export default function ProfilePage() {
  const { user, logout } = useAuthStore();
  const { theme, setTheme } = useTheme();
  const router = useRouter();
  const [editing, setEditing] = useState(false);

  return (
    <div className="space-y-6 max-w-2xl">
      <div><h1 className="text-2xl font-bold flex items-center gap-2"><User className="h-6 w-6 text-primary" />Perfil</h1><p className="text-muted-foreground">Gerencie sua conta e preferências</p></div>

      {/* User Info */}
      <Card>
        <CardHeader><CardTitle>Informações da Conta</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-2 gap-4">
            {[["Nome", user?.full_name || "—"], ["Email", user?.email || "—"], ["Usuário", user?.username || "—"], ["Plano", user?.plan || "free"]].map(([l, v]) => (
              <div key={l}><p className="text-xs text-muted-foreground">{l}</p><p className="font-medium">{v}</p></div>
            ))}
          </div>
          <div className="flex items-center gap-2">
            <Badge variant="success" className="capitalize">{user?.role}</Badge>
            {user?.is_verified && <Badge variant="outline">Verificado</Badge>}
          </div>
        </CardContent>
      </Card>

      {/* Preferences */}
      <Card>
        <CardHeader><CardTitle>Preferências</CardTitle></CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2"><Globe className="h-4 w-4 text-muted-foreground" /><span className="text-sm">Idioma</span></div>
            <select className="rounded-lg border px-3 py-1.5 text-sm" defaultValue="pt-BR">
              <option value="pt-BR">Português (BR)</option><option value="en">English</option><option value="es">Español</option>
            </select>
          </div>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">{theme === "dark" ? <Moon className="h-4 w-4" /> : <Sun className="h-4 w-4" />}<span className="text-sm">Tema</span></div>
            <div className="flex rounded-lg border"><button onClick={() => setTheme("light")} className={`px-3 py-1.5 text-sm ${theme==="light"?"bg-primary text-primary-foreground":""} rounded-l-lg`}>Claro</button><button onClick={() => setTheme("dark")} className={`px-3 py-1.5 text-sm ${theme==="dark"?"bg-primary text-primary-foreground":""}`}>Escuro</button><button onClick={() => setTheme("system")} className={`px-3 py-1.5 text-sm ${theme==="system"?"bg-primary text-primary-foreground":""} rounded-r-lg`}>Auto</button></div>
          </div>
        </CardContent>
      </Card>

      {/* Security */}
      <Card>
        <CardHeader><CardTitle className="flex items-center gap-2"><Shield className="h-5 w-5" />Segurança</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          <Button variant="outline" className="w-full justify-start">Alterar Senha</Button>
          <Button variant="outline" className="w-full justify-start">Configurar Autenticação de Dois Fatores (MFA)</Button>
        </CardContent>
      </Card>

      {/* Responsible Gaming */}
      <Card className="border-amber-200 dark:border-amber-800">
        <CardHeader><CardTitle className="flex items-center gap-2 text-amber-800 dark:text-amber-400"><AlertTriangle className="h-5 w-5" />Jogo Responsável</CardTitle></CardHeader>
        <CardContent className="space-y-3">
          <p className="text-sm text-amber-700 dark:text-amber-300">Defina limites para manter o controle sobre suas apostas.</p>
          <div className="grid grid-cols-2 gap-3">
            <div><label className="text-xs">Limite Diário de Perda</label><Input type="number" placeholder="R$ 0,00" /></div>
            <div><label className="text-xs">Tempo Máximo de Sessão (min)</label><Input type="number" placeholder="60" /></div>
          </div>
          <div className="flex gap-2">
            <Button variant="outline" size="sm" className="text-amber-600">Pausa Voluntária</Button>
            <Button variant="outline" size="sm" className="text-red-600">Autoexclusão</Button>
          </div>
          <p className="text-[10px] text-muted-foreground">Se precisar de ajuda, entre em contato com canais de apoio ao jogo responsável.</p>
        </CardContent>
      </Card>

      <Button variant="destructive" onClick={() => { logout(); router.push("/"); }} className="w-full"><LogOut className="h-4 w-4" /> Sair da Conta</Button>
    </div>
  );
}
