import type { Metadata } from "next";
import { TryIt } from "@/components/try/TryIt";

export const metadata: Metadata = {
  title: "Try it",
  description: "Paste promotional copy and check it against the current FDA label in your browser.",
};

export default function TryPage() {
  return (
    <div className="container container-wide section">
      <p className="eyebrow">Try it</p>
      <h1>Check your own copy</h1>
      <p className="lede">
        Paste promotional copy and name the drug. Your browser fetches the current label from openFDA, splits it into passages by
        section, finds the claims, links each one to the passages that bear on it and to those that state its figures, and runs
        the measurement checks. Nothing leaves your browser except the label request, and the judge request if you add a key.
      </p>
      <p className="small muted" style={{ maxWidth: "60em" }}>
        This is a TypeScript port of the core&apos;s first pass. Tests run it against the Python code on every claim of the published
        run and require the same passages, scores and check wording. The model steps (verdict, re-judge, second look) are ported
        too, but run only with your key.
      </p>
      <div style={{ marginTop: 28 }}>
        <TryIt />
      </div>
    </div>
  );
}
