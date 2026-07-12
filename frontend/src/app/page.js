"use client";
import { useEffect } from "react";
import { useRouter } from "next/navigation";

export default function Home() {
  const router = useRouter();

  useEffect(() => {
    // In mock mode, auto-seed the broker so the user skips onboarding
    // and lands directly on the populated dashboard.
    let brokerId = localStorage.getItem("saathi_broker_id");
    if (!brokerId) {
      // Seed mock broker
      localStorage.setItem("saathi_broker_id", "1");
      localStorage.setItem("saathi_broker_name", "Apex Securities Ltd");
      brokerId = "1";
    }
    router.replace("/dashboard");
  }, [router]);

  return (
    <div className="flex items-center justify-center min-h-screen">
      <div className="animate-pulse text-accent text-xl">Loading Saathi...</div>
    </div>
  );
}
