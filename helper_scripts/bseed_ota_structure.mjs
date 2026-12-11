// Offline structural check only. No transport, image creation or approval.
function crcTelink(bytes) {
  let r = 0xffffffff;
  for (const b of bytes) {
    r ^= b;
    for (let i=0;i<8;i++) r=(r>>>1)^((r&1)?0xedb88320:0);
  }
  return r>>>0;
}
function validateImage(data, expected) {
  const errors = [];
  if (!expected || typeof expected !== "object") return ["missing image expectations"];
  if (!(data instanceof Uint8Array) || data.length < 62) return ["truncated OTA header"];
  const v = new DataView(data.buffer, data.byteOffset, data.byteLength);
  const u16 = n => v.getUint16(n, true), u32 = n => v.getUint32(n, true);
  if (u32(0) !== 0x0beef11e) errors.push("OTA magic");
  if (u16(4) !== 0x0100 || u16(6) !== 56 || u16(8) !== 0) errors.push("unsupported OTA header");
  if (u16(10) !== 4417) errors.push("manufacturer code");
  const type = expected.stage === "stock-transition" ? 54179 : expected.stage === "custom-update" ? 47006 : -1;
  if (u16(12) !== type) errors.push("image type or stage");
  if (!Number.isInteger(expected.version) || expected.version < 0 || expected.version > 0xffffffff || u32(14) !== expected.version) errors.push("file version");
  if (u16(18) !== 2) errors.push("stack version");
  if (u32(52) !== data.length) errors.push("outer size");
  if (u16(56) !== 0 || u32(58) !== data.length - 62) errors.push("subelement");
  const p = data.subarray(62);
  if (p.length < 36) return [...errors, "truncated Telink payload"];
  const iv = new DataView(p.buffer, p.byteOffset, p.byteLength);
  if (p[6] !== 0x5d || p[7] !== 2) errors.push("Telink OTA magic");
  if (iv.getUint32(8,true) !== 0x544c4e4b) errors.push("Telink boot flag");
  if (iv.getUint32(24,true) !== p.length || (p.length-4)%16 !== 0) errors.push("Telink length or padding");
  if (crcTelink(p.subarray(0,-4)) !== iv.getUint32(p.length-4,true)) errors.push("Telink CRC");
  if (expected.stage === "stock-transition") {
    const src = expected.source;
    if (src !== 0x8000 && src !== 0x20000) errors.push("unverified relocation source");
    else if (Math.ceil(p.length/4096)*4096 > 0x40000-src) errors.push("relocation overlap");
  }
  if (Math.ceil(p.length/4096)*4096 > 0x40000) errors.push("slot capacity");
  // Conservative SDK limit for 512 KiB flash until the exact board layout is proven.
  if (p.length >= 208*1024) errors.push("conservative SDK capacity");
  return errors;
}
export {crcTelink, validateImage};
