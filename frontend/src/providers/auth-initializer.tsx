"use client";

import { useEffect, useState } from "react";

export function AuthInitializer({ children }: { children: React.ReactNode }) {
  const [isHydrated, setIsHydrated] = useState(false);

  useEffect(() => {
    // Push to next tick to avoid synchronous cascading render warning
    const t = setTimeout(() => setIsHydrated(true), 0);
    return () => clearTimeout(t);
  }, []);

  if (!isHydrated) {
    return null; // Prevents hydration mismatch between SSR & Client storage
  }

  return <>{children}</>;
}
