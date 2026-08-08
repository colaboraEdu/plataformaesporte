"use client";

import { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Cookie, X } from "lucide-react";

export function CookieConsent() {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const consented = localStorage.getItem("cookie_consent");
    if (!consented) setVisible(true);
  }, []);

  const accept = () => {
    localStorage.setItem("cookie_consent", "accepted");
    setVisible(false);
  };

  const reject = () => {
    localStorage.setItem("cookie_consent", "rejected");
    setVisible(false);
  };

  if (!visible) return null;

  return (
    <div className="fixed bottom-4 left-4 right-4 sm:left-auto sm:right-4 sm:max-w-md z-50 animate-in slide-in-from-bottom-4">
      <div className="bg-card border rounded-xl shadow-2xl p-5 space-y-3">
        <div className="flex items-start gap-3">
          <Cookie className="h-5 w-5 text-primary flex-shrink-0 mt-0.5" />
          <div className="flex-1">
            <p className="text-sm font-medium">Este site usa cookies</p>
            <p className="text-xs text-muted-foreground mt-1">
              Utilizamos cookies essenciais para o funcionamento da plataforma e cookies analíticos para melhorar sua experiência. 
              <a href="/termos" className="text-primary hover:underline ml-1">Saiba mais</a>
            </p>
          </div>
          <button onClick={reject} className="text-muted-foreground hover:text-foreground"><X className="h-4 w-4" /></button>
        </div>
        <div className="flex gap-2">
          <Button variant="outline" size="sm" onClick={reject} className="flex-1">Rejeitar</Button>
          <Button size="sm" onClick={accept} className="flex-1">Aceitar</Button>
        </div>
      </div>
    </div>
  );
}
