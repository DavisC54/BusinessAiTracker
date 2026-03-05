"use client";

import { useState } from "react";
import { useAuth } from "@/hooks/useAuth";
import { createCheckout } from "@/lib/api";
import { Check } from "lucide-react";

const FREE_FEATURES = [
  "3 clip uploads",
  "AI analysis per clip",
  "5 skill category scores",
  "Basic improvement tips",
  "Ad-supported",
];

const PRO_FEATURES = [
  "Unlimited clip uploads",
  "AI analysis per clip",
  "5 skill category scores",
  "Detailed mistake breakdown",
  "Pro player comparison",
  "Practice drills for each weakness",
  "Key moment timeline",
  "Performance trend tracking",
  "Priority processing",
  "Ad-free experience",
];

export default function PricingPage() {
  const { user } = useAuth();
  const [loading, setLoading] = useState<string | null>(null);

  const handleCheckout = async (plan: "monthly" | "yearly") => {
    setLoading(plan);
    try {
      const { checkout_url } = await createCheckout(plan);
      window.location.href = checkout_url;
    } catch {
      alert("Could not start checkout. Please try again.");
    } finally {
      setLoading(null);
    }
  };

  return (
    <div className="mx-auto max-w-5xl px-6 py-16">
      <div className="mb-12 text-center">
        <h1 className="text-4xl font-bold text-white">Level Up Your Game</h1>
        <p className="mt-3 text-lg text-dark-200">
          Choose the plan that fits your grind
        </p>
      </div>

      <div className="grid gap-8 md:grid-cols-3">
        {/* Free */}
        <PlanCard
          name="Free"
          price="$0"
          period="forever"
          features={FREE_FEATURES}
          buttonText={user ? "Current Plan" : "Get Started"}
          buttonHref={user ? undefined : "/register"}
          disabled={!!user}
        />

        {/* Monthly */}
        <PlanCard
          name="Pro Monthly"
          price="$9.99"
          period="/month"
          features={PRO_FEATURES}
          highlight
          buttonText={
            loading === "monthly"
              ? "Redirecting..."
              : user?.is_pro
                ? "Current Plan"
                : "Go Pro"
          }
          onAction={() => handleCheckout("monthly")}
          disabled={user?.is_pro || loading === "monthly"}
        />

        {/* Yearly */}
        <PlanCard
          name="Pro Yearly"
          price="$79.99"
          period="/year"
          badge="Save 33%"
          features={PRO_FEATURES}
          buttonText={
            loading === "yearly"
              ? "Redirecting..."
              : user?.is_pro
                ? "Current Plan"
                : "Go Pro Yearly"
          }
          onAction={() => handleCheckout("yearly")}
          disabled={user?.is_pro || loading === "yearly"}
        />
      </div>
    </div>
  );
}

function PlanCard({
  name,
  price,
  period,
  badge,
  features,
  buttonText,
  buttonHref,
  highlight,
  disabled,
  onAction,
}: {
  name: string;
  price: string;
  period: string;
  badge?: string;
  features: string[];
  buttonText: string;
  buttonHref?: string;
  highlight?: boolean;
  disabled?: boolean;
  onAction?: () => void;
}) {
  const borderClass = highlight ? "border-brand-500" : "border-dark-500";
  const btnClass = highlight
    ? "bg-brand-600 hover:bg-brand-700 text-white"
    : "bg-dark-500 hover:bg-dark-400 text-dark-50";

  const Wrapper = buttonHref ? "a" : "button";

  return (
    <div
      className={`relative flex flex-col rounded-xl border ${borderClass} bg-dark-700 p-8`}
    >
      {badge && (
        <span className="absolute -top-3 right-4 rounded-full bg-green-600 px-3 py-1 text-xs font-semibold text-white">
          {badge}
        </span>
      )}
      <h3 className="text-lg font-semibold text-white">{name}</h3>
      <div className="mt-4">
        <span className="text-4xl font-bold text-white">{price}</span>
        <span className="text-dark-200">{period}</span>
      </div>
      <ul className="mt-6 flex-1 space-y-3">
        {features.map((f) => (
          <li key={f} className="flex items-start gap-2 text-sm text-dark-100">
            <Check className="mt-0.5 h-4 w-4 flex-shrink-0 text-brand-400" />
            {f}
          </li>
        ))}
      </ul>
      <Wrapper
        {...(buttonHref ? { href: buttonHref } : {})}
        onClick={onAction}
        disabled={disabled}
        className={`mt-8 w-full rounded-lg px-6 py-3 text-center font-semibold transition disabled:opacity-50 ${btnClass}`}
      >
        {buttonText}
      </Wrapper>
    </div>
  );
}
