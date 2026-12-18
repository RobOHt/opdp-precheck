import type { Metadata } from "next";
import { CaseList } from "@/components/CaseList";
import { loadIndex } from "@/lib/data/server";

export const metadata: Metadata = {
  title: "Cases",
  description: "Every FDA letter in the evaluation, with what the check caught and missed.",
};

export default function CasesPage() {
  const index = loadIndex();
  const graded = index.cases.filter((c) => c.graded).length;
  return (
    <div className="container section">
      <p className="eyebrow">Cases</p>
      <h1>FDA letters and the pieces they cite</h1>
      <p className="lede">
        Each case is one OPDP untitled or warning letter. Open a case to see the promotional piece with every claim located, the
        findings, the label passages behind them, and how they line up with what the FDA cited.
      </p>
      <p className="small muted" style={{ maxWidth: "60em" }}>
        {index.cases.length} letters from 2023 to 2026, {graded} of them graded in run {index.run_name}. A letter is graded when at
        least one thing the FDA cites can be judged from the piece and its label, and the exhibit is a document the check can read.
        The others have pages too, with the FDA records and the reason they were left out.
      </p>
      <CaseList cases={index.cases} />
    </div>
  );
}
