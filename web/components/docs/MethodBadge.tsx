import type { HttpMethod } from "@/lib/endpoints";

export function MethodBadge({ method }: { method: HttpMethod }) {
  return <span className={`method method--${method.toLowerCase()}`}>{method}</span>;
}
