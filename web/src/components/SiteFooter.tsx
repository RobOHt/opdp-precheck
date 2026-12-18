import Link from "next/link";
import { SITE } from "@/lib/site";

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="container">
        <div>
          <p>
            <strong>{SITE.name}</strong> is an independent demo by {SITE.author}. It is not affiliated with Solstice Health,
            Veeva or the FDA, and it is not regulatory advice.
          </p>
          <p>
            Sources: FDA Office of Prescription Drug Promotion untitled and warning letters and the exhibits FDA published with
            them; DailyMed prescribing information pinned to the version in force on each letter date; openFDA for the live
            label in Try it.
          </p>
        </div>
        <div>
          <p>
            <Link href="/method/">How it works and its limits</Link>
          </p>
          <p>
            <a href={SITE.repoUrl}>Source code on GitHub</a>
          </p>
        </div>
      </div>
    </footer>
  );
}
