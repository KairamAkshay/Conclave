"use client";

import { useState, useEffect } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { usePathname } from "next/navigation";
import { Sidebar } from "./Sidebar";
import { TopBar } from "./TopBar";
import { Intro } from "./Intro";

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const [introSeen, setIntroSeen] = useState<boolean | null>(null);

  useEffect(() => {
    const seen = localStorage.getItem("conclave_intro_seen");
    if (seen === "true") {
      setIntroSeen(true);
    } else {
      setIntroSeen(false);
    }
  }, []);

  const handleIntroComplete = () => {
    localStorage.setItem("conclave_intro_seen", "true");
    setIntroSeen(true);
  };

  // Prevent hydration mismatch by not rendering until introSeen is determined
  if (introSeen === null) {
    return <div style={{ background: "var(--bg-base)", width: "100vw", height: "100vh" }} />;
  }

  if (pathname === '/boot') {
    return <div style={{ height: "100vh", overflow: "hidden", background: "#fafaf7" }}>{children}</div>;
  }

  return (
    <AnimatePresence mode="wait">
      {!introSeen ? (
        <Intro key="intro" onComplete={handleIntroComplete} />
      ) : (
        <motion.div
          key="app"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.8, ease: "easeOut" }}
          style={{ display: "flex", height: "100vh", overflow: "hidden" }}
        >
          <Sidebar />
          <div
            style={{
              flex: 1,
              display: "flex",
              flexDirection: "column",
              overflow: "hidden",
            }}
          >
            <TopBar />
            <main
              style={{
                flex: 1,
                overflow: "auto",
                background: "var(--bg-base)",
                position: "relative"
              }}
            >
              <AnimatePresence mode="wait">
                <motion.div
                  key={pathname}
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -10 }}
                  transition={{ duration: 0.3, ease: "easeInOut" }}
                  style={{ height: "100%" }}
                >
                  {children}
                </motion.div>
              </AnimatePresence>
            </main>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
