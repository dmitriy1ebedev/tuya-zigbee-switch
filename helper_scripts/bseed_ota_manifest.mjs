// Offline comparison with an independently reviewed manifest. Not deployment approval.
import {createHash} from "node:crypto";
import {validateImage} from "./bseed_ota_structure.mjs";

export function validateArtifact(data, manifest) {
  if (!manifest || typeof manifest !== "object") return ["missing reviewed manifest"];
  if (!(data instanceof Uint8Array)) return ["invalid artifact bytes"];
  const errors = validateImage(data, manifest);
  if (manifest.model !== "TS011F" || manifest.manufacturer !== "_TZ3210_zifx0xoj") errors.push("board manifest identity");
  if (typeof manifest.sourceCommit !== "string" || !/^[0-9a-f]{40}$/i.test(manifest.sourceCommit)) errors.push("source commit format");
  if (!Number.isSafeInteger(manifest.byteLength) || manifest.byteLength !== data.length) errors.push("manifest byte length");
  if (typeof manifest.sha512 !== "string" || !/^[0-9a-f]{128}$/i.test(manifest.sha512)) errors.push("missing or invalid SHA-512");
  else if (createHash("sha512").update(data).digest("hex") !== manifest.sha512.toLowerCase()) errors.push("SHA-512 mismatch");
  return errors;
}
