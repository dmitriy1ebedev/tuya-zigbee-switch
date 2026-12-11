import {createHash} from "node:crypto";
import assert from "node:assert/strict";
import {test} from "node:test";
import {crcTelink} from "../helper_scripts/bseed_ota_structure.mjs";
import {validateArtifact} from "../helper_scripts/bseed_ota_manifest.mjs";

function fixture() {
  const b=new Uint8Array(130),v=new DataView(b.buffer),p=new DataView(b.buffer,62);
  for(const [off,val] of [[4,0x100],[6,56],[8,0],[10,4417],[12,54179],[18,2],[56,0]])v.setUint16(off,val,true);
  for(const [off,val] of [[0,0x0beef11e],[14,0xffffffff],[52,b.length],[58,68]])v.setUint32(off,val,true);
  p.setUint16(6,0x025d,true);p.setUint32(8,0x544c4e4b,true);p.setUint32(24,68,true);p.setUint32(64,crcTelink(b.subarray(62,-4)),true);
  const manifest={model:"TS011F",manufacturer:"_TZ3210_zifx0xoj",sourceCommit:"a".repeat(40),stage:"stock-transition",version:0xffffffff,source:0x8000,byteLength:b.length,sha512:createHash("sha512").update(b).digest("hex")};
  return {b,manifest};
}
test("manifest matches synthetic artifact",()=>{const {b,manifest}=fixture();assert.deepEqual(validateArtifact(b,manifest),[])});
test("missing manifest",()=>assert.ok(validateArtifact(fixture().b,null).includes("missing reviewed manifest")));
test("wrong board",()=>{const {b,manifest}=fixture();assert.ok(validateArtifact(b,{...manifest,manufacturer:"other"}).includes("board manifest identity"))});
test("wrong length",()=>{const {b,manifest}=fixture();assert.ok(validateArtifact(b,{...manifest,byteLength:b.length-1}).includes("manifest byte length"))});
test("unresolved commit",()=>{const {b,manifest}=fixture();assert.ok(validateArtifact(b,{...manifest,sourceCommit:"main"}).includes("source commit format"))});
test("missing digest",()=>{const {b,manifest}=fixture();assert.ok(validateArtifact(b,{...manifest,sha512:""}).includes("missing or invalid SHA-512"))});
test("different digest",()=>{const {b,manifest}=fixture();assert.ok(validateArtifact(b,{...manifest,sha512:"0".repeat(128)}).includes("SHA-512 mismatch"))});
test("recomputed CRC cannot substitute for reviewed digest",()=>{const {b,manifest}=fixture();b[94]^=1;new DataView(b.buffer).setUint32(b.length-4,crcTelink(b.subarray(62,-4)),true);assert.deepEqual(validateArtifact(b,manifest),["SHA-512 mismatch"])});
