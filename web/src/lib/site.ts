export const SITE = {
  name: "OPDP Precheck",
  author: "Robin Zhong",
  description:
    "A pre-MLR claim check for pharma promotional pieces, graded against the FDA's own enforcement letters.",
  /** The source repository, linked from the header, footer and Method page. */
  repoUrl: "https://github.com/RobOHt/opdp-precheck",
  /** Case featured on the overview page; falls back to the graded case with the most caught records. */
  featuredCase: "2026-04-22_NIKTIMVO_192125",
  /** FDA record featured on the overview when the run caught it; otherwise a caught record of the case is used. */
  featuredRecord: "2026-04-22_NIKTIMVO_192125#r2",
} as const;

export const NAV = [
  { href: "/cases/", label: "Cases" },
  { href: "/results/", label: "Results" },
  { href: "/try/", label: "Try it" },
  { href: "/method/", label: "Method" },
] as const;
