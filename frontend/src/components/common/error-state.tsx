import { AlertTriangle } from "lucide-react";

import { Button } from "@/components/ui/button";

interface ErrorStateProps {
  title?: string;
  description?: string;
  onRetry?: () => void;
}

export function ErrorState({
  title = "Something went wrong",
  description = "Failed to load data from the server. Please try again.",
  onRetry,
}: ErrorStateProps) {
  return (
    <div className="flex flex-col items-center justify-center rounded-xl border border-red-200 bg-red-50 p-8 text-center dark:border-red-900/50 dark:bg-red-950/20">
      <AlertTriangle className="mb-4 h-10 w-10 text-red-600 dark:text-red-400" />
      <h3 className="text-lg font-semibold text-red-900 dark:text-red-300">{title}</h3>
      <p className="mt-1 max-w-sm text-sm text-red-600 dark:text-red-400">{description}</p>
      {onRetry && (
        <Button variant="outline" onClick={onRetry} className="mt-4 border-red-300 hover:bg-red-100 dark:border-red-800 dark:hover:bg-red-900">
          Try Again
        </Button>
      )}
    </div>
  );
}
