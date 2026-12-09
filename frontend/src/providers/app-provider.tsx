"use client";

import { Toaster } from "sonner";

import { AuthInitializer } from "./auth-initializer";
import { QueryProvider } from "./query-provider";
import { ThemeProvider } from "./theme-provider";

export function AppProvider({ children }: { children: React.ReactNode }) {
  return (
    <ThemeProvider
      attribute="class"
      defaultTheme="light"
      enableSystem={false}
      disableTransitionOnChange
    >
      <QueryProvider>
        <AuthInitializer>
          {children}
          <Toaster position="top-right" richColors closeButton />
        </AuthInitializer>
      </QueryProvider>
    </ThemeProvider>
  );
}
