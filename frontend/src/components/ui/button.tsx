import * as React from "react";
import { cva, type VariantProps } from "class-variance-authority";

import { cn } from "@/lib/utils";

const buttonVariants = cva(
  [
    "inline-flex items-center justify-center whitespace-nowrap",
    "font-medium transition-all duration-200 ease-out",
    "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-2",
    "disabled:pointer-events-none disabled:opacity-50",
    "active:scale-[0.97]",
    "select-none cursor-pointer",
  ].join(" "),
  {
    variants: {
      variant: {
        default: [
          "bg-indigo-600 text-white shadow-sm shadow-indigo-600/20",
          "hover:bg-indigo-500 hover:shadow-md hover:shadow-indigo-500/25",
          "dark:bg-indigo-600 dark:hover:bg-indigo-500",
        ].join(" "),
        gradient: [
          "bg-gradient-to-r from-indigo-600 to-purple-600 text-white",
          "shadow-md shadow-indigo-500/25",
          "hover:from-indigo-500 hover:to-purple-500 hover:shadow-lg hover:shadow-indigo-500/30 hover:-translate-y-0.5",
        ].join(" "),
        destructive: [
          "bg-red-600 text-white shadow-sm shadow-red-600/20",
          "hover:bg-red-500 hover:shadow-md",
          "dark:bg-red-700 dark:hover:bg-red-600",
        ].join(" "),
        outline: [
          "border border-slate-200 bg-white text-slate-900",
          "hover:bg-slate-50 hover:border-slate-300",
          "dark:border-slate-800 dark:bg-slate-950 dark:text-slate-100",
          "dark:hover:bg-slate-900 dark:hover:border-slate-700",
          "shadow-sm",
        ].join(" "),
        secondary: [
          "bg-indigo-50 text-indigo-700 border border-indigo-100",
          "hover:bg-indigo-100",
          "dark:bg-indigo-950/50 dark:text-indigo-300 dark:border-indigo-900/50",
          "dark:hover:bg-indigo-950",
        ].join(" "),
        ghost: [
          "text-slate-700 hover:bg-slate-100 hover:text-slate-900",
          "dark:text-slate-300 dark:hover:bg-slate-800/80 dark:hover:text-white",
        ].join(" "),
        link: "text-indigo-600 underline-offset-4 hover:underline dark:text-indigo-400 h-auto! p-0!",
      },
      size: {
        default: "h-10 rounded-lg px-4 py-2 text-sm",
        sm: "h-8 rounded-md px-3 text-xs",
        md: "h-10 rounded-lg px-5 text-sm",
        lg: "h-12 rounded-xl px-7 text-base",
        xl: "h-14 rounded-xl px-10 text-base",
        icon: "h-10 w-10 rounded-lg",
        "icon-sm": "h-8 w-8 rounded-md",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
);

export interface ButtonProps
  extends React.ButtonHTMLAttributes<HTMLButtonElement>,
    VariantProps<typeof buttonVariants> {}

const Button = React.forwardRef<HTMLButtonElement, ButtonProps>(
  ({ className, variant, size, ...props }, ref) => {
    return (
      <button
        className={cn(buttonVariants({ variant, size, className }))}
        ref={ref}
        {...props}
      />
    );
  }
);
Button.displayName = "Button";

export { Button, buttonVariants };
