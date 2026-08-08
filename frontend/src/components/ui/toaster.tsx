"use client";

import { Toaster as Sonner } from "sonner";

export function Toaster() {
  return (
    <Sonner
      position="bottom-right"
      toastOptions={{
        className: "border bg-card text-card-foreground shadow-lg",
        duration: 4000,
      }}
    />
  );
}
