import { lstatSync } from "node:fs";

// A local hold is independent of the HTTP session and the public release gate.
export function recoveryLocked() {
  return !!lstatSync(".local/studio-recovery.lock", { throwIfNoEntry: false });
}
