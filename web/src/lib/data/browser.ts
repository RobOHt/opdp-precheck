/**
 * Browser side data access: the full label is lazy loaded by the label viewer.
 */
import { DATA_FILES, dataUrl } from "./paths";
import type { Label, VaultPayload } from "./types";
import { validateLabel } from "./validate";

const inflight = new Map<string, Promise<Label>>();

export function fetchLabel(setid: string, version: number): Promise<Label> {
  const rel = DATA_FILES.labelFile(setid, version);
  let p = inflight.get(rel);
  if (!p) {
    p = fetch(dataUrl(rel))
      .then((res) => {
        if (!res.ok) throw new Error(`Could not load the label (HTTP ${res.status}).`);
        return res.json();
      })
      .then((raw) => validateLabel(rel, raw));
    p.catch(() => inflight.delete(rel));
    inflight.set(rel, p);
  }
  return p;
}

const vaultInflight = new Map<string, Promise<VaultPayload>>();

/** The Vault payload of one exhibit (vault/<letter_id>/<exhibit>.json). */
export function fetchVault(path: string): Promise<VaultPayload> {
  let p = vaultInflight.get(path);
  if (!p) {
    p = fetch(dataUrl(path)).then((res) => {
      if (!res.ok) throw new Error(`Could not load the Vault payload (HTTP ${res.status}).`);
      return res.json() as Promise<VaultPayload>;
    });
    p.catch(() => vaultInflight.delete(path));
    vaultInflight.set(path, p);
  }
  return p;
}
