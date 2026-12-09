import * as React from "react";

import { cn } from "@/lib/utils";

export function TableWrapper({
  children,
  className,
}: {
  children: React.ReactNode;
  className?: string;
}) {
  return (
    <div className={cn("relative w-full overflow-x-auto rounded-xl border border-slate-200 bg-white shadow-sm dark:border-slate-800 dark:bg-slate-950", className)}>
      <table className="w-full text-left text-sm text-slate-700 dark:text-slate-300">
        {children}
      </table>
    </div>
  );
}
