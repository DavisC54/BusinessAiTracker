"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { getClip, analyzeClip } from "@/lib/api";
import ScoreRing from "@/components/ScoreRing";
import { ArrowLeft, RefreshCw } from "lucide-react";

interface Analysis {
  overall_score: number;
  aim_score: number;
  positioning_score: number;
  utility_score: number;
  game_sense_score: number;
  crosshair_placement_score: number;
  summary: string;
  mistakes: string;
  improvements: string;
  pro_comparison: string;
  key_moments: string;
}

interface ClipData {
  id: string;
  title: string;
  description: string;
  game: string;
  status: string;
  duration_seconds: number;
  file_size_mb: number;
  created_at: string;
  analysis: Analysis | null;
}

export default function ClipDetailPage() {
  const { id } = useParams();
  const [clip, setClip] = useState<ClipData | null>(null);
  const [loading, setLoading] = useState(true);
  const [reanalyzing, setReanalyzing] = useState(false);

  useEffect(() => {
    if (id) {
      getClip(id as string)
        .then(setClip)
        .finally(() => setLoading(false));
    }
  }, [id]);

  const handleReanalyze = async () => {
    if (!clip) return;
    setReanalyzing(true);
    try {
      const updated = await analyzeClip(clip.id);
      setClip(updated);
    } finally {
      setReanalyzing(false);
    }
  };

  if (loading) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center text-dark-200">
        Loading...
      </div>
    );
  }

  if (!clip) {
    return (
      <div className="flex min-h-[60vh] items-center justify-center text-dark-200">
        Clip not found
      </div>
    );
  }

  const analysis = clip.analysis;
  const mistakes = analysis ? safeParseJSON(analysis.mistakes) : [];
  const improvements = analysis ? safeParseJSON(analysis.improvements) : [];
  const keyMoments = analysis ? safeParseJSON(analysis.key_moments) : [];

  return (
    <div className="mx-auto max-w-5xl px-6 py-10">
      <Link
        href="/dashboard"
        className="mb-6 inline-flex items-center gap-1 text-sm text-dark-200 hover:text-white"
      >
        <ArrowLeft className="h-4 w-4" /> Back to Dashboard
      </Link>

      <div className="mb-8 flex items-start justify-between">
        <div>
          <h1 className="text-3xl font-bold text-white">{clip.title}</h1>
          <p className="mt-1 text-dark-200">
            {clip.game} &bull; {clip.duration_seconds}s &bull;{" "}
            {clip.file_size_mb}MB &bull;{" "}
            {new Date(clip.created_at).toLocaleDateString()}
          </p>
          {clip.description && (
            <p className="mt-2 text-dark-100">{clip.description}</p>
          )}
        </div>
        <button
          onClick={handleReanalyze}
          disabled={reanalyzing || clip.status === "processing"}
          className="flex items-center gap-2 rounded-lg border border-dark-400 px-4 py-2 text-sm text-dark-100 transition hover:bg-dark-600 disabled:opacity-50"
        >
          <RefreshCw
            className={`h-4 w-4 ${reanalyzing ? "animate-spin" : ""}`}
          />
          Re-analyze
        </button>
      </div>

      {!analysis ? (
        <div className="rounded-xl border border-dark-500 bg-dark-700 p-12 text-center">
          <p className="text-dark-200">
            {clip.status === "processing"
              ? "Analysis in progress..."
              : clip.status === "failed"
                ? "Analysis failed. Try re-analyzing."
                : "This clip hasn't been analyzed yet."}
          </p>
        </div>
      ) : (
        <div className="space-y-8">
          {/* Scores */}
          <div className="rounded-xl border border-dark-500 bg-dark-700 p-8">
            <h2 className="mb-6 text-xl font-semibold text-white">
              Performance Scores
            </h2>
            <div className="flex flex-wrap justify-center gap-8">
              <ScoreRing
                score={analysis.overall_score}
                size={100}
                label="Overall"
              />
              <ScoreRing score={analysis.aim_score} size={80} label="Aim" />
              <ScoreRing
                score={analysis.positioning_score}
                size={80}
                label="Positioning"
              />
              <ScoreRing
                score={analysis.utility_score}
                size={80}
                label="Utility"
              />
              <ScoreRing
                score={analysis.game_sense_score}
                size={80}
                label="Game Sense"
              />
              <ScoreRing
                score={analysis.crosshair_placement_score}
                size={80}
                label="Crosshair"
              />
            </div>
          </div>

          {/* Summary */}
          <div className="rounded-xl border border-dark-500 bg-dark-700 p-8">
            <h2 className="mb-3 text-xl font-semibold text-white">Summary</h2>
            <p className="text-dark-100">{analysis.summary}</p>
          </div>

          {/* Mistakes */}
          {mistakes.length > 0 && (
            <div className="rounded-xl border border-dark-500 bg-dark-700 p-8">
              <h2 className="mb-4 text-xl font-semibold text-white">
                Mistakes Found
              </h2>
              <div className="space-y-4">
                {mistakes.map((m: any, i: number) => (
                  <div
                    key={i}
                    className="rounded-lg border border-dark-400 bg-dark-600 p-4"
                  >
                    <div className="flex items-center gap-2">
                      <span className="rounded bg-red-900/40 px-2 py-0.5 text-xs text-red-300">
                        {m.timestamp || `#${i + 1}`}
                      </span>
                      <span className="font-medium text-white">
                        {m.description}
                      </span>
                    </div>
                    <p className="mt-2 text-sm text-dark-100">
                      <strong className="text-green-400">Fix:</strong> {m.fix}
                    </p>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Improvements */}
          {improvements.length > 0 && (
            <div className="rounded-xl border border-dark-500 bg-dark-700 p-8">
              <h2 className="mb-4 text-xl font-semibold text-white">
                How to Improve
              </h2>
              <div className="space-y-4">
                {improvements.map((imp: any, i: number) => (
                  <div
                    key={i}
                    className="rounded-lg border border-dark-400 bg-dark-600 p-4"
                  >
                    <span className="mb-2 inline-block rounded bg-brand-900/40 px-2 py-0.5 text-xs capitalize text-brand-300">
                      {imp.category}
                    </span>
                    <p className="font-medium text-white">{imp.tip}</p>
                    {imp.drill && (
                      <p className="mt-2 text-sm text-dark-100">
                        <strong className="text-brand-400">Drill:</strong>{" "}
                        {imp.drill}
                      </p>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Pro comparison */}
          {analysis.pro_comparison && (
            <div className="rounded-xl border border-dark-500 bg-dark-700 p-8">
              <h2 className="mb-3 text-xl font-semibold text-white">
                How a Pro Would Play This
              </h2>
              <p className="text-dark-100">{analysis.pro_comparison}</p>
            </div>
          )}

          {/* Key moments */}
          {keyMoments.length > 0 && (
            <div className="rounded-xl border border-dark-500 bg-dark-700 p-8">
              <h2 className="mb-4 text-xl font-semibold text-white">
                Key Moments
              </h2>
              <div className="space-y-2">
                {keyMoments.map((m: any, i: number) => (
                  <div
                    key={i}
                    className="flex items-center gap-3 rounded-lg bg-dark-600 px-4 py-3"
                  >
                    <span className="font-mono text-sm text-dark-200">
                      {formatTime(m.time)}
                    </span>
                    <span
                      className={`rounded px-2 py-0.5 text-xs ${
                        m.rating === "good"
                          ? "bg-green-900/40 text-green-300"
                          : m.rating === "bad"
                            ? "bg-red-900/40 text-red-300"
                            : "bg-dark-400 text-dark-100"
                      }`}
                    >
                      {m.rating}
                    </span>
                    <span className="text-dark-100">{m.event}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function safeParseJSON(str: string): any[] {
  try {
    return JSON.parse(str);
  } catch {
    return [];
  }
}

function formatTime(seconds: number): string {
  const m = Math.floor(seconds / 60);
  const s = Math.floor(seconds % 60);
  return `${m}:${s.toString().padStart(2, "0")}`;
}
