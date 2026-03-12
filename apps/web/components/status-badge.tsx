import clsx from "clsx";

import type { components } from "@/lib/api/generated";
import { statusLabels, statusTone } from "@/lib/domain";

export default function StatusBadge({
  status,
}: {
  status: components["schemas"]["ProcedureStatus"];
}) {
  return (
    <span
      className={clsx(
        "inline-flex rounded-full px-3 py-1 text-xs font-semibold uppercase tracking-[0.18em]",
        statusTone[status],
      )}
    >
      {statusLabels[status]}
    </span>
  );
}
