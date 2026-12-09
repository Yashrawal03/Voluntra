"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { HeartHandshake, X } from "lucide-react";
import { motion } from "framer-motion";

import { NavItem } from "@/config/navigation";
import { cn } from "@/lib/utils";
import { useSidebarStore } from "@/stores/use-sidebar-store";

interface SidebarProps {
  navItems: NavItem[];
  roleTitle: string;
  isMobileOpen?: boolean;
  onMobileClose?: () => void;
}

export function Sidebar({
  navItems,
  roleTitle,
  isMobileOpen = false,
  onMobileClose,
}: SidebarProps) {
  const pathname = usePathname();
  const { isCollapsed } = useSidebarStore();

  const renderNavLinks = (collapsed: boolean = false) => (
    <nav className="flex-1 space-y-1.5 px-3 py-4 overflow-y-auto">
      {navItems.map((item) => {
        const Icon = item.icon;
        const isActive =
          pathname === item.href ||
          (item.href !== "/dashboard" &&
            item.href !== "/organizer/dashboard" &&
            item.href !== "/admin/dashboard" &&
            pathname.startsWith(item.href));

        return (
          <Link
            key={item.href}
            href={item.href}
            onClick={onMobileClose}
            className={cn(
              "group flex items-center gap-3 rounded-xl px-3 py-2.5 text-xs font-semibold transition-all duration-200",
              isActive
                ? "bg-indigo-600 text-white shadow-md shadow-indigo-600/20 dark:bg-indigo-600"
                : "text-slate-600 hover:bg-slate-100 hover:text-slate-900 dark:text-slate-400 dark:hover:bg-slate-800/80 dark:hover:text-white",
              collapsed && "justify-center px-0"
            )}

          >
            <Icon
              className={cn(
                "h-4 w-4 shrink-0 transition-transform group-hover:scale-110",
                isActive ? "text-white" : "text-slate-500 dark:text-slate-400"
              )}
            />
            {!collapsed && <span className="truncate">{item.title}</span>}
            {!collapsed && item.badge && (
              <span
                className={cn(
                  "ml-auto rounded-md px-1.5 py-0.5 text-[9px] font-bold uppercase tracking-wider",
                  isActive
                    ? "bg-white/20 text-white"
                    : "bg-indigo-100 text-indigo-700 dark:bg-indigo-950 dark:text-indigo-300"
                )}
              >
                {item.badge}
              </span>
            )}
          </Link>
        );
      })}
    </nav>
  );

  return (
    <>
      {/* Desktop Collapsible Sidebar */}
      <aside
        className={cn(
          "hidden md:flex flex-col border-r border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-950 transition-all duration-300 z-40 h-screen sticky top-0",
          isCollapsed ? "w-20" : "w-64"
        )}
      >
        {/* Brand Header */}
        <div className="flex h-16 items-center border-b border-slate-200/80 px-4 dark:border-slate-800/80">
          <Link href="/" className="flex items-center gap-3 overflow-hidden">
            <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-gradient-to-tr from-indigo-600 to-purple-600 text-white shadow-md shadow-indigo-500/20">
              <HeartHandshake className="h-5 w-5" />
            </div>
            {!isCollapsed && (
              <div className="flex flex-col">
                <span className="text-base font-bold tracking-tight text-slate-900 dark:text-white leading-tight">
                  Voluntra
                </span>
                <span className="text-[10px] font-bold text-indigo-600 dark:text-indigo-400 uppercase tracking-widest -mt-0.5">
                  {roleTitle}
                </span>
              </div>
            )}
          </Link>
        </div>

        {/* Nav Items */}
        {renderNavLinks(isCollapsed)}
      </aside>

      {/* Mobile Drawer Navigation */}
      {isMobileOpen && (
        <div className="fixed inset-0 z-50 flex md:hidden">
          {/* Backdrop */}
          <div
            onClick={onMobileClose}
            className="fixed inset-0 bg-slate-950/60 backdrop-blur-sm transition-opacity"
          />

          {/* Drawer Menu */}
          <motion.div
            initial={{ x: "-100%" }}
            animate={{ x: 0 }}
            exit={{ x: "-100%" }}
            transition={{ duration: 0.3 }}
            className="relative flex w-72 max-w-full flex-col bg-white dark:bg-slate-950 shadow-2xl z-50 h-full"
          >
            <div className="flex h-16 items-center justify-between border-b border-slate-200 px-4 dark:border-slate-800">
              <Link href="/" className="flex items-center gap-2.5">
                <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-indigo-600 text-white">
                  <HeartHandshake className="h-4 w-4" />
                </div>
                <span className="text-lg font-bold text-slate-900 dark:text-white">
                  Voluntra <span className="text-xs text-indigo-500 font-medium">({roleTitle})</span>
                </span>
              </Link>
              <button
                onClick={onMobileClose}
                className="rounded-lg p-1.5 text-slate-500 hover:bg-slate-100 dark:hover:bg-slate-800"
              >
                <X className="h-5 w-5" />
              </button>
            </div>

            {renderNavLinks(false)}
          </motion.div>
        </div>
      )}
    </>
  );
}
