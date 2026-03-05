"use client";

/**
 * Circular score indicator with animated fill.
 */
export default function ScoreRing({
  score,
  size = 80,
  label,
}: {
  score: number;
  size?: number;
  label?: string;
}) {
  const radius = (size - 8) / 2;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  const color =
    score >= 80
      ? "#40c057"
      : score >= 60
        ? "#fab005"
        : score >= 40
          ? "#fd7e14"
          : "#fa5252";

  return (
    <div className="flex flex-col items-center gap-1">
      <svg width={size} height={size} className="-rotate-90">
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke="#373a40"
          strokeWidth={4}
        />
        <circle
          cx={size / 2}
          cy={size / 2}
          r={radius}
          fill="none"
          stroke={color}
          strokeWidth={4}
          strokeDasharray={circumference}
          strokeDashoffset={offset}
          strokeLinecap="round"
          className="score-ring"
        />
      </svg>
      <span
        className="absolute text-lg font-bold"
        style={{ color, marginTop: size / 2 - 12 }}
      >
        {score}
      </span>
      {label && <span className="text-xs text-dark-200">{label}</span>}
    </div>
  );
}
