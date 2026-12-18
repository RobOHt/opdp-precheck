import type { Metadata } from "next";
import Link from "next/link";
import { SITE } from "@/lib/site";
import { checkLabel } from "@/lib/vocab";

export const metadata: Metadata = {
  title: "Method",
  description: "How the check works, how it is graded against FDA letters, and the limits of that grading.",
};

const STEPS: [string, string][] = [
  ["extract", "Finds the claims in the piece's text as exact spans, with their page and box. With a model, it asks for verbatim spans and locates each one; without one, it keeps sentences with numbers, efficacy verbs, comparisons or safety words."],
  ["retrieve", "For each claim, the five label passages that bear on it most, by BM25 over passages indexed with their section titles (embeddings can be fused in by reciprocal rank). A long claim that makes several statements is also searched part by part."],
  ["measure", "Passages that state the claim's own figures or name its trial are added, so a number the label does state is not judged missing because search ranked it lower. Then the deterministic checks listed below run over all of them, before any judgment."],
  ["judge", "Claude reads each claim with its checks, its passages and the opening paragraphs of their sections, the indication and any boxed warning, and returns a verdict, a severity, OPDP categories, a short message and verbatim evidence. At most eight claims per call."],
  ["verify", "Every quote must appear verbatim in the passage it cites. Quotes that do not are dropped, and a verdict left without evidence is downgraded: nothing is must fix without a verified quote. If too many fail, the batch is judged once more. Claims judged unsupported or needing another reference get a second look, with the passages a clause by clause search of the label adds."],
  ["risk", "Piece level: is each boxed warning and warning named, with prominence comparable to the benefits, and is the indication complete?"],
  ["assemble", "The report: claims, findings, summary counts, and the run record of every step taken."],
];

const CHECKS: [string, string][] = [
  ["numbers_match", "Every percentage, ratio, count, time point and dose in the claim appears in a linked passage."],
  ["exclusivity_language", "Only, first, first and only, number one, leading, unique."],
  ["absolute_safety", "Safe, no side effects, well tolerated, gentle, and reassurance that side effects resolve."],
  ["superlatives", "Best, fastest, strongest, powerful, proven."],
  ["timing_claim", "Fast, rapid, starts working, lasting; compared with the label's time points."],
  ["comparative_without_h2h", "Versus, better than, superior, when no linked passage names the comparator."],
  ["responder_subset", "Rates among responders instead of everyone treated."],
  ["population_scope", "Ages, line of therapy, severity or combination terms that Indications and Usage does not support."],
  ["pro_claim", "Quality of life, feeling, everyday life, symptom improvement."],
  ["weak_evidence_terms", "Post hoc, exploratory, subgroup, open label, single arm, real world, data on file, in the claim or its source passage."],
];

export default function MethodPage() {
  return (
    <div className="container section">
      <div className="prose">
        <p className="eyebrow">Method</p>
        <h1>How it works, and what the grading can and cannot show</h1>
        <p className="lede">
          The check works the way a careful reviewer does: find each claim, open the label at the right place, measure what can be
          measured, and only then make a judgment that cites the label word for word.
        </p>

        <h2>The pipeline</h2>
        <p>
          A LangGraph state graph runs these steps in order and records each one in the run. It has a budget of twelve model calls
          per piece, so a run cannot loop or grow without limit.
        </p>
      </div>
      <ol className="pipeline" style={{ maxWidth: "52em" }}>
        {STEPS.map(([name, text]) => (
          <li key={name}>
            <code>{name}</code>
            <span>{text}</span>
          </li>
        ))}
      </ol>
      <div className="prose">
        <h3>Measurement checks come first</h3>
        <p>
          They are plain code, so they are cheap, repeatable and testable. They do not decide anything on their own; they tell the
          judge and the reviewer where to look.
        </p>
        <ul>
          {CHECKS.map(([name, text]) => (
            <li key={name}>
              <strong>{checkLabel(name)}.</strong> {text}
            </li>
          ))}
        </ul>

        <h3>Evidence is verbatim or it does not count</h3>
        <p>
          Every judgment must quote the passage it relies on, character for character after normalizing quotes, dashes, case and
          spacing. A supported verdict that loses its evidence becomes unsupported and goes to review. Any other verdict without
          evidence keeps its verdict but drops to review. This is what lets a reviewer trust a finding at a glance: the highlighted
          words are really in the label.
        </p>

        <h3>The label is pinned to a date</h3>
        <p>
          A piece is judged against the prescribing information in force when it ran: the DailyMed version published on or before
          the letter date, not today&apos;s label. Labels change, and a claim that is fine today may not have been then.
        </p>

        <h2 id="grading">How grading against FDA letters works</h2>
        <p>
          FDA&apos;s Office of Prescription Drug Promotion publishes its untitled and warning letters. Each one quotes the claims it
          objects to, explains why, and often names the label section. That is adjudicated ground truth, gathered in a gold set of
          letters from 2023 to 2026, each with its exhibit and its pinned label.
        </p>
        <ul>
          <li>
            <strong>What is graded.</strong> Claims the FDA cites that someone holding only the piece and the pinned label could
            judge, and every omission. Presentation findings, which depend on video, audio or layout, are listed as not assessed.
          </li>
          <li>
            <strong>Matching.</strong> A claim the check extracted matches an FDA quoted claim when their words overlap with a token
            F1 of at least 0.5, or when 80% of the letter&apos;s words appear in order inside it.
          </li>
          <li>
            <strong>Caught.</strong> A matched claim has a finding that is anything other than supported or not assessed. An omission
            is caught when a piece level finding lists at least one of the risks the FDA says are missing, or flags the indication
            when that is what is missing.
          </li>
          <li>
            <strong>Linking.</strong> For claims where the letter names a label section, how often the top one and top three
            evidence passages fall in that section, against BM25 alone.
          </li>
          <li>
            <strong>Controls.</strong> Claims written to be faithful to the label, some of them repaired versions of claims the FDA
            cited, should pass. Two shares are reported: judged supported with a pass, and given no must fix finding (a review would
            not block submission).
          </li>
          <li>
            <strong>Unconfirmed flags.</strong> Findings on claims the letter does not mention are reported per piece, not counted as
            false positives, and so are must fix findings on those claims.
          </li>
          <li>
            <strong>Development and test.</strong> Prompts and rules were tuned on letters dated before 2026 and their controls; the
            2026 letters were held out, and the Results page reports the two sets side by side.
          </li>
        </ul>

        <h3 id="scope">Which letters are graded</h3>
        <p>
          A letter is in scope when at least one thing the FDA cites can be judged from the piece and its label, and the exhibit is
          a document the check can read. Letters with no exhibit, with only a video, or whose every objection rests on facts outside
          the label (a study design detail, another product&apos;s approval) are out of scope. They still have case pages, with the
          FDA&apos;s records and the reason they were left out, and they do not count in the results.
        </p>

        <h2>Limits</h2>
        <ul>
          <li>
            <strong>Letters are not exhaustive.</strong> Every letter says so. A flag the FDA did not mention may still be right, and
            a clean letter section is not a clean piece.
          </li>
          <li>
            <strong>TV ads depend on video and audio.</strong> Major statement findings, dual modality and distracting visuals cannot
            be judged from text, so those letters are mostly out of scope.
          </li>
          <li>
            <strong>Some letters rely on studies outside the label.</strong> When the FDA&apos;s reasoning needs a study design detail
            or another product&apos;s approval, the record is marked as needing another reference and is not graded as a miss.
          </li>
          <li>
            <strong>Older letters may be in model training data.</strong> Results are split before and after July 1, 2026, so the
            later letters show how the check does on material the model cannot have seen.
          </li>
          <li>
            <strong>Exhibits are often scans.</strong> Text comes from OCR when there is no usable text layer, and claims are shown as
            the OCR read them.
          </li>
          <li>
            <strong>Recall against letters is not approval.</strong> This is a pre-check that helps a reviewer start in the right
            place. It does not replace medical, legal and regulatory review.
          </li>
        </ul>

        <h2>Try it runs the same code paths</h2>
        <p>
          The <Link href="/try/">Try it</Link> page runs extraction, retrieval, the figure anchored passages and the measurement checks
          as a TypeScript port in the browser, with BM25 only (no embedding model). Tests compare it with the Python core claim by
          claim on every claim of the published run: the same passages with the same scores, the same checks with the same wording.
          The judge prompt is generated from the Python prompt module and checked byte for byte.
        </p>

        <h2>Data sources</h2>
        <ul>
          <li>
            <a href="https://www.fda.gov/drugs/warning-letters-and-notice-violation-letters-pharmaceutical-companies/untitled-letters">
              FDA OPDP untitled letters
            </a>{" "}
            and{" "}
            <a href="https://www.fda.gov/inspections-compliance-enforcement-and-criminal-investigations/compliance-actions-and-activities/warning-letters">
              warning letters
            </a>
            , with the exhibits FDA published alongside them.
          </li>
          <li>
            <a href="https://dailymed.nlm.nih.gov/dailymed/">DailyMed</a> structured product labels, pinned to the version in force on
            each letter date.
          </li>
          <li>
            <a href="https://open.fda.gov/apis/drug/label/">openFDA drug labels</a>, for the current label used on the{" "}
            <Link href="/try/">Try it</Link> page.
          </li>
          <li>
            The Veeva Vault API v26.3 documentation for the annotation export (anchors, document links and notes).
          </li>
        </ul>

        <h2>About this demo</h2>
        <div className="callout">
          <p style={{ margin: 0 }}>
            OPDP Precheck is an independent demo by Robin Zhong. It is not affiliated with, endorsed by or connected to Solstice
            Health, Veeva Systems or the U.S. Food and Drug Administration. It is not regulatory, legal or medical advice, and every
            MLR decision belongs to qualified reviewers. Product names appear only because the FDA&apos;s public letters discuss them.
          </p>
        </div>
        <p>
          The source code is on <a href={SITE.repoUrl}>GitHub</a>.
        </p>
      </div>
    </div>
  );
}
