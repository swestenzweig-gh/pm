"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { KanbanBoard } from "@/components/KanbanBoard";
import { isAuthenticated, logout } from "@/lib/auth";

export default function Home() {
  const router = useRouter();
  const [authenticated, setAuthenticated] = useState(false);

  useEffect(() => {
    isAuthenticated().then((ok) => {
      if (ok) {
        setAuthenticated(true);
      } else {
        router.replace("/login");
      }
    });
  }, [router]);

  const handleLogout = async () => {
    await logout();
    router.replace("/login");
  };

  return authenticated ? <KanbanBoard onLogout={handleLogout} /> : null;
}
