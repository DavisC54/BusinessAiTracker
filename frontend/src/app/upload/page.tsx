"use client";

import { useState, useRef } from "react";
import { useRouter } from "next/navigation";
import { uploadClip, analyzeClip } from "@/lib/api";
import { Upload, FileVideo } from "lucide-react";

const GAMES = [
  { value: "valorant", label: "Valorant" },
  { value: "cs2", label: "CS2" },
  { value: "apex", label: "Apex Legends" },
  { value: "overwatch2", label: "Overwatch 2" },
  { value: "fortnite", label: "Fortnite" },
];

export default function UploadPage() {
  const [file, setFile] = useState<File | null>(null);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [game, setGame] = useState("valorant");
  const [uploading, setUploading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [error, setError] = useState("");
  const fileInputRef = useRef<HTMLInputElement>(null);
  const router = useRouter();

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    const dropped = e.dataTransfer.files[0];
    if (dropped) setFile(dropped);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file) return;
    setError("");
    setUploading(true);

    try {
      const clip = await uploadClip(file, title, description, game);
      setUploading(false);
      setAnalyzing(true);

      // Auto-trigger analysis
      await analyzeClip(clip.id);
      router.push(`/clips/${clip.id}`);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Upload failed");
      setUploading(false);
      setAnalyzing(false);
    }
  };

  return (
    <div className="mx-auto max-w-2xl px-6 py-10">
      <h1 className="mb-2 text-3xl font-bold text-white">Upload Clip</h1>
      <p className="mb-8 text-dark-200">
        Upload your gameplay clip and our AI will analyze it instantly.
      </p>

      {error && (
        <div className="mb-4 rounded-lg bg-red-900/30 px-4 py-3 text-sm text-red-300">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Dropzone */}
        <div
          onClick={() => fileInputRef.current?.click()}
          onDragOver={(e) => e.preventDefault()}
          onDrop={handleDrop}
          className="flex cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-dark-400 bg-dark-700 p-12 transition hover:border-brand-500"
        >
          {file ? (
            <div className="flex items-center gap-3">
              <FileVideo className="h-8 w-8 text-brand-400" />
              <div>
                <p className="font-semibold text-white">{file.name}</p>
                <p className="text-sm text-dark-200">
                  {(file.size / (1024 * 1024)).toFixed(1)} MB
                </p>
              </div>
            </div>
          ) : (
            <>
              <Upload className="mb-3 h-10 w-10 text-dark-300" />
              <p className="text-dark-100">
                Drag and drop or <span className="text-brand-400">browse</span>
              </p>
              <p className="mt-1 text-sm text-dark-300">
                MP4, MOV, AVI, MKV, WebM — up to 500MB
              </p>
            </>
          )}
          <input
            ref={fileInputRef}
            type="file"
            accept="video/*"
            onChange={(e) => setFile(e.target.files?.[0] || null)}
            className="hidden"
          />
        </div>

        <div>
          <label className="mb-1 block text-sm text-dark-100">Title</label>
          <input
            type="text"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
            placeholder="e.g. Ascent A-site retake"
            className="w-full rounded-lg border border-dark-400 bg-dark-600 px-4 py-2 text-white focus:border-brand-500 focus:outline-none"
          />
        </div>

        <div>
          <label className="mb-1 block text-sm text-dark-100">
            Description (optional)
          </label>
          <textarea
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            placeholder="Any context about this clip — what you were trying to do, what went wrong, etc."
            rows={3}
            className="w-full rounded-lg border border-dark-400 bg-dark-600 px-4 py-2 text-white focus:border-brand-500 focus:outline-none"
          />
        </div>

        <div>
          <label className="mb-1 block text-sm text-dark-100">Game</label>
          <select
            value={game}
            onChange={(e) => setGame(e.target.value)}
            className="w-full rounded-lg border border-dark-400 bg-dark-600 px-4 py-2 text-white focus:border-brand-500 focus:outline-none"
          >
            {GAMES.map((g) => (
              <option key={g.value} value={g.value}>
                {g.label}
              </option>
            ))}
          </select>
        </div>

        <button
          type="submit"
          disabled={!file || !title || uploading || analyzing}
          className="w-full rounded-lg bg-brand-600 py-3 font-semibold text-white transition hover:bg-brand-700 disabled:opacity-50"
        >
          {analyzing
            ? "Analyzing gameplay..."
            : uploading
              ? "Uploading..."
              : "Upload & Analyze"}
        </button>
      </form>
    </div>
  );
}
