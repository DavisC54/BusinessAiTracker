"use client";

import Link from "next/link";
import { Target, Upload, BarChart3, Trophy } from "lucide-react";

export default function Home() {
  return (
    <div className="flex flex-col">
      {/* Hero */}
      <section className="flex flex-col items-center justify-center px-6 py-24 text-center">
        <h1 className="text-5xl font-bold tracking-tight md:text-7xl">
          Your AI <span className="gradient-text">Gaming Coach</span>
        </h1>
        <p className="mt-6 max-w-2xl text-lg text-dark-100">
          Upload your gameplay clips and get instant, pro-level coaching feedback.
          GameSensei analyzes your aim, positioning, utility usage, and game sense —
          then teaches you exactly how to improve.
        </p>
        <div className="mt-10 flex gap-4">
          <Link
            href="/register"
            className="rounded-lg bg-brand-600 px-8 py-3 font-semibold text-white transition hover:bg-brand-700"
          >
            Start Free
          </Link>
          <Link
            href="/pricing"
            className="rounded-lg border border-dark-400 px-8 py-3 font-semibold text-dark-50 transition hover:bg-dark-600"
          >
            View Plans
          </Link>
        </div>
      </section>

      {/* How it works */}
      <section className="mx-auto max-w-6xl px-6 py-20">
        <h2 className="mb-16 text-center text-3xl font-bold">How It Works</h2>
        <div className="grid gap-8 md:grid-cols-3">
          <FeatureCard
            icon={<Upload className="h-8 w-8 text-brand-400" />}
            title="Upload Your Clip"
            description="Record your gameplay and upload it. We support Valorant, CS2, Apex, and more."
          />
          <FeatureCard
            icon={<Target className="h-8 w-8 text-brand-400" />}
            title="AI Analyzes Your Play"
            description="Our AI watches your clip frame-by-frame, scoring your aim, positioning, utility, and game sense."
          />
          <FeatureCard
            icon={<BarChart3 className="h-8 w-8 text-brand-400" />}
            title="Get Pro-Level Feedback"
            description="Receive detailed coaching: what you did wrong, what a pro would do differently, and drills to improve."
          />
        </div>
      </section>

      {/* Social proof */}
      <section className="border-t border-dark-500 px-6 py-20">
        <div className="mx-auto max-w-4xl text-center">
          <h2 className="mb-4 text-3xl font-bold">Level Up Like the Pros</h2>
          <p className="text-lg text-dark-100">
            GameSensei studies how professional players move, aim, and make decisions —
            then compares your gameplay against that standard. It&apos;s like having a
            top-tier coach reviewing every single round.
          </p>
          <div className="mt-12 grid gap-8 md:grid-cols-3">
            <StatCard value="5" label="Skill categories scored" />
            <StatCard value="20+" label="Frames analyzed per clip" />
            <StatCard value="Pro" label="Comparison included" />
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="px-6 py-20 text-center">
        <h2 className="mb-4 text-3xl font-bold">Ready to Get Better?</h2>
        <p className="mb-8 text-dark-100">
          Upload your first clip free. No credit card required.
        </p>
        <Link
          href="/register"
          className="rounded-lg bg-brand-600 px-10 py-4 text-lg font-semibold text-white transition hover:bg-brand-700"
        >
          Get Started Free
        </Link>
      </section>
    </div>
  );
}

function FeatureCard({
  icon,
  title,
  description,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
}) {
  return (
    <div className="rounded-xl border border-dark-500 bg-dark-700 p-8 text-center">
      <div className="mb-4 flex justify-center">{icon}</div>
      <h3 className="mb-2 text-xl font-semibold text-white">{title}</h3>
      <p className="text-dark-100">{description}</p>
    </div>
  );
}

function StatCard({ value, label }: { value: string; label: string }) {
  return (
    <div>
      <div className="text-4xl font-bold text-brand-400">{value}</div>
      <div className="mt-1 text-dark-200">{label}</div>
    </div>
  );
}
