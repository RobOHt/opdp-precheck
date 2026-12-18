import type { MatchStatus, MeasurementStatus, Severity } from "@/lib/data/types";

type IconProps = { className?: string };

export function MustFixIcon({ className }: IconProps) {
  return (
    <svg viewBox="0 0 16 16" className={className} aria-hidden="true">
      <path d="M5.2 1h5.6L15 5.2v5.6L10.8 15H5.2L1 10.8V5.2z" fill="currentColor" />
      <path d="M8 4.2v4.6" stroke="#fff" strokeWidth="1.8" strokeLinecap="round" />
      <circle cx="8" cy="11.4" r="1.05" fill="#fff" />
    </svg>
  );
}

export function ReviewIcon({ className }: IconProps) {
  return (
    <svg viewBox="0 0 16 16" className={className} aria-hidden="true">
      <path d="M8 1.2 15.2 14H.8z" fill="currentColor" />
      <path d="M8 5.6v4" stroke="#fff" strokeWidth="1.7" strokeLinecap="round" />
      <circle cx="8" cy="11.9" r="0.95" fill="#fff" />
    </svg>
  );
}

export function PassIcon({ className }: IconProps) {
  return (
    <svg viewBox="0 0 16 16" className={className} aria-hidden="true">
      <circle cx="8" cy="8" r="7" fill="currentColor" />
      <path d="m4.8 8.2 2.2 2.2 4.2-4.6" stroke="#fff" strokeWidth="1.8" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}

export function MissedIcon({ className }: IconProps) {
  return (
    <svg viewBox="0 0 16 16" className={className} aria-hidden="true">
      <circle cx="8" cy="8" r="7" fill="currentColor" />
      <path d="m5.4 5.4 5.2 5.2m0-5.2-5.2 5.2" stroke="#fff" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  );
}

export function NotAssessedIcon({ className }: IconProps) {
  return (
    <svg viewBox="0 0 16 16" className={className} aria-hidden="true">
      <circle cx="8" cy="8" r="6.2" fill="none" stroke="currentColor" strokeWidth="1.6" />
      <path d="M5 8h6" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" />
    </svg>
  );
}

export function InfoIcon({ className }: IconProps) {
  return (
    <svg viewBox="0 0 16 16" className={className} aria-hidden="true">
      <circle cx="8" cy="8" r="6.2" fill="none" stroke="currentColor" strokeWidth="1.5" />
      <path d="M8 7.2v4" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" />
      <circle cx="8" cy="4.9" r="0.95" fill="currentColor" />
    </svg>
  );
}

export function SeverityIcon({ severity, className }: { severity: Severity } & IconProps) {
  if (severity === "must_fix") return <MustFixIcon className={className} />;
  if (severity === "review") return <ReviewIcon className={className} />;
  return <PassIcon className={className} />;
}

export function MatchIcon({ status, className }: { status: MatchStatus } & IconProps) {
  if (status === "caught") return <PassIcon className={className} />;
  if (status === "missed") return <MissedIcon className={className} />;
  return <NotAssessedIcon className={className} />;
}

export function MeasurementIcon({ status, className }: { status: MeasurementStatus } & IconProps) {
  if (status === "flag") return <span style={{ color: "var(--review-line)" }}><ReviewIcon className={className} /></span>;
  if (status === "pass") return <span style={{ color: "var(--pass-line)" }}><PassIcon className={className} /></span>;
  return <span style={{ color: "var(--ink-3)" }}><InfoIcon className={className} /></span>;
}

export function BrandMark({ className }: IconProps) {
  return (
    <svg viewBox="0 0 28 28" className={className} aria-hidden="true">
      <rect x="1" y="1" width="26" height="26" rx="6" fill="#1f4fb8" />
      <rect x="7" y="6.5" width="11" height="15" rx="1.5" fill="none" stroke="#fff" strokeWidth="1.6" />
      <path d="M9.5 11h6M9.5 14h4" stroke="#fff" strokeWidth="1.4" strokeLinecap="round" />
      <path d="m15.5 18.5 2.2 2.2 4.3-5" stroke="#ffec99" strokeWidth="2" fill="none" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  );
}
