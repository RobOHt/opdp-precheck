"use client";

import { useEffect, useState } from "react";
import { fetchVault } from "@/lib/data/browser";
import { dataUrl } from "@/lib/data/paths";

const TYPE_LABEL: Record<string, string> = {
  anchor__sys: "anchors on the label",
  document_link__sys: "links from claims to anchors",
  note__sys: "reviewer notes",
};

/** The Vault annotation payload of one exhibit, loaded when the reader asks for it. */
export function VaultPanel({
  path,
  counts,
  fileName,
  exhibitName,
}: {
  path: string;
  counts: Record<string, number>;
  fileName: string;
  exhibitName: string | null;
}) {
  const [json, setJson] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [open, setOpen] = useState(false);
  const [expanded, setExpanded] = useState(false);
  const [copied, setCopied] = useState(false);

  useEffect(() => {
    if (!open || json !== null) return;
    let live = true;
    fetchVault(path)
      .then((payload) => live && setJson(JSON.stringify(payload, null, 2)))
      .catch((e: Error) => live && setError(e.message));
    return () => {
      live = false;
    };
  }, [open, json, path]);

  const copy = async () => {
    try {
      const text = json ?? JSON.stringify(await fetchVault(path), null, 2);
      await navigator.clipboard.writeText(text);
      setCopied(true);
      setTimeout(() => setCopied(false), 1800);
    } catch {
      setCopied(false);
    }
  };

  const entries = Object.entries(counts);

  return (
    <section className="panel" aria-labelledby="vault-heading">
      <div className="panel-head">
        <div>
          <p className="eyebrow">Export</p>
          <h2 id="vault-heading">Veeva Vault payload{exhibitName ? `: ${exhibitName}` : ""}</h2>
          <p className="small muted" style={{ margin: "6px 0 0", maxWidth: "52em" }}>
            Annotation batches for Vault PromoMats (POST /api/v26.3/objects/documents/annotations/batch): an anchor on the label for
            each quoted passage, a link from each claim on the piece to its anchors, and a note for each finding that is not a pass.
          </p>
          {entries.length ? (
            <ul className="chips" style={{ marginTop: 10 }}>
              {entries.map(([type, n]) => (
                <li key={type} className="chip">
                  {n} {TYPE_LABEL[type] ?? type}
                </li>
              ))}
            </ul>
          ) : null}
        </div>
        <div style={{ display: "flex", gap: 8, flexWrap: "wrap" }}>
          <a className="btn btn-small btn-primary" href={dataUrl(path)} download={fileName}>
            Download JSON
          </a>
          <button type="button" className="btn btn-small" onClick={copy}>
            {copied ? "Copied" : "Copy"}
          </button>
          <button
            type="button"
            className="btn btn-small"
            aria-expanded={open}
            aria-controls="vault-json"
            onClick={() => setOpen((o) => !o)}
          >
            {open ? "Hide JSON" : "View JSON"}
          </button>
        </div>
      </div>
      {open ? (
        <div className="panel-body" id="vault-json">
          {error ? (
            <p className="notice notice-error">{error}</p>
          ) : json === null ? (
            <p className="progress">
              <span className="spinner" aria-hidden="true" /> Loading the payload
            </p>
          ) : (
            <>
              <pre className={`json-view${expanded ? "" : " is-collapsed"}`} tabIndex={0} aria-label="Vault payload JSON">
                {json}
              </pre>
              <button type="button" className="link-button small" style={{ marginTop: 8 }} onClick={() => setExpanded((e) => !e)}>
                {expanded ? "Show less" : "Show all"}
              </button>
            </>
          )}
        </div>
      ) : null}
      <p className="visually-hidden" role="status" aria-live="polite">
        {copied ? "Copied to the clipboard." : ""}
      </p>
    </section>
  );
}
