"use client";
import { useState } from "react";
import { useRouter } from "next/navigation";
import { motion, AnimatePresence } from "framer-motion";
import { onboardBroker } from "@/lib/api";

const STEPS = [
  {
    question: "What's your business?",
    subtitle: "We'll customize your compliance checklist based on this.",
    key: "business_type",
    options: [
      { label: "Stockbroker", value: "stockbroker", icon: "📈" },
    ],
  },
  {
    question: "How many clients do you have?",
    subtitle: "This helps us figure out which rules apply to you.",
    key: "client_count_range",
    options: [
      { label: "Less than 1,000", value: "<1000", icon: "🏠" },
      { label: "1,000 to 50,000", value: "1000-50000", icon: "🏢" },
      { label: "More than 50,000", value: "50000+", icon: "🏙️" },
    ],
  },
  {
    question: "Do you run algo trading for clients?",
    subtitle: "Algorithmic trading through APIs, bots, or automated strategies.",
    key: "algo_trading",
    options: [
      { label: "Yes", value: true, icon: "🤖" },
      { label: "No", value: false, icon: "🚫" },
    ],
  },
];

export default function OnboardPage() {
  const router = useRouter();
  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState({});
  const [loading, setLoading] = useState(false);

  const current = STEPS[step];

  const handleSelect = async (value) => {
    const updated = { ...answers, [current.key]: value };
    setAnswers(updated);

    if (step < STEPS.length - 1) {
      setStep(step + 1);
    } else {
      // Final step — submit
      setLoading(true);
      try {
        const result = await onboardBroker({
          business_type: updated.business_type,
          client_count_range: updated.client_count_range,
          algo_trading: updated.algo_trading,
        });
        localStorage.setItem("saathi_broker_id", result.broker_id);
        localStorage.setItem("saathi_broker_name", result.name);
        router.push("/dashboard");
      } catch (err) {
        console.error("Onboarding failed:", err);
        setLoading(false);
      }
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-background p-4">
      <div className="w-full max-w-lg">
        {/* Progress bar */}
        <div className="flex gap-2 mb-8">
          {STEPS.map((_, i) => (
            <div
              key={i}
              className={`h-1.5 flex-1 rounded-full transition-colors duration-300 ${
                i <= step ? "bg-accent-light" : "bg-border"
              }`}
            />
          ))}
        </div>

        {/* Logo */}
        <div className="text-center mb-10">
          <h1 className="text-3xl font-bold text-accent-light mb-2">
            🛡️ Saathi
          </h1>
          <p className="text-muted text-sm">
            Your compliance co-pilot — let's set you up in 3 quick steps
          </p>
        </div>

        <AnimatePresence mode="wait">
          {loading ? (
            <motion.div
              key="loading"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              className="text-center py-16"
            >
              <div className="inline-block w-8 h-8 border-2 border-accent-light border-t-transparent rounded-full animate-spin mb-4" />
              <p className="text-muted">Building your checklist...</p>
            </motion.div>
          ) : (
            <motion.div
              key={step}
              initial={{ opacity: 0, x: 40 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -40 }}
              transition={{ duration: 0.25 }}
            >
              <h2 className="text-2xl font-semibold mb-2">{current.question}</h2>
              <p className="text-muted text-sm mb-8">{current.subtitle}</p>

              <div className="flex flex-col gap-3">
                {current.options.map((opt) => (
                  <button
                    key={String(opt.value)}
                    onClick={() => handleSelect(opt.value)}
                    className="flex items-center gap-4 p-5 rounded-xl bg-card border border-border
                      hover:border-accent-light hover:bg-card-hover transition-all duration-200
                      text-left group cursor-pointer"
                  >
                    <span className="text-2xl">{opt.icon}</span>
                    <span className="text-base font-medium group-hover:text-accent-light transition-colors">
                      {opt.label}
                    </span>
                  </button>
                ))}
              </div>

              {step > 0 && (
                <button
                  onClick={() => setStep(step - 1)}
                  className="mt-6 text-sm text-muted hover:text-foreground transition-colors cursor-pointer"
                >
                  ← Go back
                </button>
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
}
