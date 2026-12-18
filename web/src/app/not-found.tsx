import Link from "next/link";

export default function NotFound() {
  return (
    <div className="container section">
      <h1>Page not found</h1>
      <p className="lede">That page does not exist here.</p>
      <p>
        <Link href="/">Go to the overview</Link> or <Link href="/cases/">browse the cases</Link>.
      </p>
    </div>
  );
}
