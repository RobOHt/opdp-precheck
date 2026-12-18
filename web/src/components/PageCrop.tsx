import type { Claim, PageInfo } from "@/lib/data/types";
import { pageImageUrl } from "@/lib/data/paths";

/** A static crop of an exhibit page around one claim, with every located claim on it outlined. */
export function PageCrop({
  page,
  claims,
  focus,
  severityOf,
  alt,
}: {
  page: PageInfo;
  claims: Claim[];
  focus: Claim;
  severityOf: (claimId: string) => string;
  alt: string;
}) {
  // the full width of the page (no words cut at the sides), about as tall as wide, centered on the claim
  const windowW = page.width;
  const windowH = Math.min(page.height, windowW * 1.05);
  const [fx0, fy0, fx1, fy1] = focus.bbox ?? [0, 0, 0, 0];
  const left = Math.max(0, Math.min(page.width - windowW, (fx0 + fx1) / 2 - windowW / 2));
  const top = Math.max(0, Math.min(page.height - windowH, (fy0 + fy1) / 2 - windowH / 2));
  return (
    <div className="feature-thumb" style={{ aspectRatio: `${windowW} / ${windowH}` }}>
      <div
        style={{
          position: "absolute",
          left: `${(-left / windowW) * 100}%`,
          width: `${(page.width / windowW) * 100}%`,
          top: `${(-top / windowH) * 100}%`,
          height: `${(page.height / windowH) * 100}%`,
        }}
      >
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={pageImageUrl(page.image!)} alt={alt} style={{ width: "100%", height: "100%" }} loading="lazy" decoding="async" />
        {claims
          .filter((c) => c.bbox && c.page === page.index)
          .map((c) => {
            const [x0, y0, x1, y1] = c.bbox!;
            return (
              <span
                key={c.id}
                aria-hidden="true"
                className={`claim-box sev-${severityOf(c.id)}${c.id === focus.id ? " is-selected" : ""}`}
                style={{
                  left: `${((x0 - 2) / page.width) * 100}%`,
                  top: `${((y0 - 2) / page.height) * 100}%`,
                  width: `${((x1 - x0 + 4) / page.width) * 100}%`,
                  height: `${((y1 - y0 + 4) / page.height) * 100}%`,
                  cursor: "default",
                }}
              />
            );
          })}
      </div>
    </div>
  );
}
