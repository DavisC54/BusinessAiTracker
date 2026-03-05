"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useAuth } from "@/hooks/useAuth";
import { listClips, getClipSummary } from "@/lib/api";
import ScoreRing from "@/components/ScoreRing";
import { Upload, TrendingUp, TrendingDown, Minus } from "lucide-react";

interface Clip {
  id: string;
  title: string;
  game: string;
  status: string;
  created_at: string;
  analysis?: {
    overall_score: number;
    aim_score: number;
    positioning_score: number;
    utility_score: number;
    game_sense_score: number;
    crosshair_placement_score: number;
    summary: string;
  };
}

interface Summary {
  total_clips: number;
  average_score: number;
  best_category: string;
  worst_category: string;
  recent_trend: string;
}

export default function DashboardPage() {
  const { user, loading: authLoading, loadUser } = useAuth();
  const [clips, setClips] = useState<Clip[]>([]);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadUser();
  }, [loadUser]);

  useEffect(() => {
    if (!user) return;
    Promise.all([listClips(), getClipSummary()])
      .then(([clipData, summaryData]) => {
        setClips(clipData);
        setSummary(summaryData);
      })
      .finally(() => setLoading(false));
  }, [user]);

  if (authLoading || loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center">
        <div className="text-dark-200">Loading...</div>
      </div>
    );
  }

  if (!user) {
    return (
      <div className="flex min-h-[60vh] flex-col items-center justify-center gap-4">
        <p className="text-dark-100">Please log in to view your dashboard.</p>
        <Link href="/login" className="text-brand-400 hover:underline">
          Log In
        </Link>
      </div>
    );
  }

  const trendIcon =
    summary?.recent_trend === "improving" ? (
      <TrendingUp className="h-5 w-5 text-green-400" />
    ) : summary?.recent_trend === "declining" ? (
      <TrendingDown className="h-5 w-5 text-red-400" />
    ) : (
      <Minus className="h-5 w-5 text-dark-200" />
    );

  return (
    <div className="mx-auto max-w-6xl px-6 py-10">
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">
            Welcome back, {user.username}
          </h1>
          <p className="text-dark-200">
            {user.primary_game.charAt(0).toUpperCase() + user.primary_game.slice(1)}
            {user.rank && ` \u2022 ${user.rank}`}
            {user.is_pro && " \u2022 Pro"}
          </p>
        </div>
        <Link
          href="/upload"
          className="flex items-center gap-2 rounded-lg bg-brand-600 px-6 py-3 font-semibold text-white transition hover:bg-brand-700"
        >
          <Upload className="h-4 w-4" />
          Upload Clip
        </Link>
      </div>

      {/* Stats overview */}
      {summary && summary.total_clips > 0 && (
        <div className="mb-10 grid gap-4 md:grid-cols-4">
          <StatBox label="Clips Analyzed" value={String(summary.total_clips)} />
          <StatBox
            label="Average Score"
            value={String(summary.average_score)}
          />
          <StatBox
            label="Strongest"
            value={formatCategory(summary.best_category)}
          />
          <div className="flex items-center gap-3 rounded-xl border border-dark-500 bg-dark-700 p-5">
            {trendIcon}
            <div>
              <div className="text-sm text-dark-200">Trend</div>
              <div className="font-semibold capitalize text-white">
                {summary.recent_trend}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Clips list */}
      <h2 className="mb-4 text-xl font-semibold text-white">Your Clips</h2>

      {clips.length === 0 ? (
        <div className="rounded-xl border border-dark-500 bg-dark-700 p-12 text-center">
          <p className="mb-4 text-dark-200">
            You haven&apos;t uploaded any clips yet.
          </p>
          <Link
            href="/upload"
            className="rounded-lg bg-brand-600 px-6 py-2 font-semibold text-white transition hover:bg-brand-700"
          >
            Upload Your First Clip
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {clips.map((clip) => (
            <Link
              key={clip.id}
              href={`/clips/${clip.id}`}
              className="flex items-center justify-between rounded-xl border border-dark-500 bg-dark-700 p-5 transition hover:border-dark-300"
            >
              <div>
                <h3 className="font-semibold text-white">{clip.title}</h3>
                <p className="text-sm text-dark-200">
                  {clip.game} &bull;{" "}
                  {new Date(clip.created_at).toLocaleDateString()} &bull;{" "}
                  <span
                    className={
                      clip.status === "analyzed"
                        ? "text-green-400"
                        : clip.status === "processing"
                          ? "text-yellow-400"
                          : clip.status === "failed"
                            ? "text-red-400"
                            : "text-dark-200"
                    }
                  >
                    {clip.status}
                  </span>
                </p>
              </div>
              {clip.analysis && (
                <div className="flex gap-4">
                  <ScoreRing
                    score={clip.analysis.overall_score}
                    size={56}
                    label="Overall"
                  />
                </div>
              )}
            </Link>
          ))}
        </div>
      )}
    </div>
  );
}

function StatBox({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-xl border border-dark-500 bg-dark-700 p-5">
      <div className="text-sm text-dark-200">{label}</div>
      <div className="mt-1 text-2xl font-bold text-white">{value}</div>
    </div>
  );
}

function formatCategory(cat: string): string {
  return cat
    .split("_")
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");
}
