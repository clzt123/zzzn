"use client";

import { Bell, Factory, LogOut, User } from "lucide-react";

export function Header() {
  return (
    <header className="flex h-14 items-center justify-between border-b border-border bg-card px-6">
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2 rounded-md border border-border bg-muted px-3 py-1.5 text-sm">
          <Factory className="h-3.5 w-3.5 text-muted-foreground" />
          <span className="text-muted-foreground">龙华厂区</span>
        </div>
      </div>

      <div className="flex items-center gap-3">
        <button className="relative rounded-md p-1.5 text-muted-foreground hover:bg-muted hover:text-foreground">
          <Bell className="h-4 w-4" />
          <span className="absolute right-1 top-1 h-2 w-2 rounded-full bg-destructive" />
        </button>

        <div className="flex items-center gap-2 rounded-md px-2 py-1 text-sm hover:bg-muted">
          <User className="h-4 w-4 text-muted-foreground" />
          <span className="text-muted-foreground">质量工程师</span>
        </div>

        <button className="rounded-md p-1.5 text-muted-foreground hover:bg-muted hover:text-destructive">
          <LogOut className="h-4 w-4" />
        </button>
      </div>
    </header>
  );
}
