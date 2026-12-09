"use client";

import { useEffect } from "react";
import { AlertCircle } from "lucide-react";

import { Button } from "@/components/ui/button";

export default function Error({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  useEffect(() => {
    console.error("Unhandled Error Caught by Boundary:", error);
  }, [error]);

  return (
    <div className="flex min-h-[70vh] flex-col items-center justify-center p-6 text-center">
      <div className="mb-4 rounded-full bg-red-100 p-4 text-red-600 dark:bg-red-950/50 dark:text-red-400">
        <AlertCircle className="h-12 w-12" />
      </div>
      <h1 className="text-2xl font-bold text-slate-900 dark:text-slate-100">Something went wrong!</h1>
      <p className="mt-2 max-w-md text-sm text-slate-500 dark:text-slate-400">
        An unexpected application error occurred. We have logged this error.
      </p>
      <Button onClick={() => reset()} className="mt-6">
        Try Again
      </Button>
    </div>
  );
}
