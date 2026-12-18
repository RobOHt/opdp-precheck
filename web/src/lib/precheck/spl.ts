/** Helpers over a parsed Label, ported from precheck/labels/spl.py. */
import type { Label, Section } from "../data/types";
import { SPL } from "./generated/python";

export function sectionById(label: Pick<Label, "sections">): Map<string, Section> {
  return new Map(label.sections.map((s) => [s.id, s]));
}

export function sectionsWithCode(label: Pick<Label, "sections">, code: string): Section[] {
  return label.sections.filter((s) => s.code === code);
}

/** Ids of the section and every section below it. */
export function descendants(label: Pick<Label, "sections">, sectionId: string): Set<string> {
  const children = new Map<string, string[]>();
  for (const s of label.sections) {
    if (s.parent_id) children.set(s.parent_id, [...(children.get(s.parent_id) ?? []), s.id]);
  }
  const out = new Set<string>();
  const stack = [sectionId];
  while (stack.length) {
    const sid = stack.pop() as string;
    if (!out.has(sid)) {
      out.add(sid);
      stack.push(...(children.get(sid) ?? []));
    }
  }
  return out;
}

/** Ids from the section's parent up to its top level section. */
export function ancestors(label: Pick<Label, "sections">, sectionId: string): string[] {
  const byId = sectionById(label);
  const out: string[] = [];
  let current = byId.get(sectionId);
  while (current && current.parent_id && !out.includes(current.parent_id)) {
    out.push(current.parent_id);
    current = byId.get(current.parent_id);
  }
  return out;
}

/** Plain text of a section and its subsections (no highlights, no per row duplicates). */
export function sectionText(label: Pick<Label, "sections" | "passages">, sectionId: string, kinds = ["paragraph", "list_item", "table"]): string {
  const ids = descendants(label, sectionId);
  return label.passages
    .filter((p) => ids.has(p.section_id) && kinds.includes(p.kind))
    .map((p) => p.text)
    .join(" ");
}

export function indicationText(label: Pick<Label, "sections" | "passages">): string {
  return sectionsWithCode(label, SPL.INDICATIONS_CODE).map((s) => sectionText(label, s.id)).join(" ");
}

export function boxedWarningText(label: Pick<Label, "sections" | "passages">): string {
  return sectionsWithCode(label, SPL.BOXED_WARNING_CODE).map((s) => sectionText(label, s.id)).join(" ");
}
