import {crcTelink, validateImage} from "../helper_scripts/bseed_ota_structure.mjs";
function fixture(size=68, type=54179, version=0xffffffff) {
  const b=new Uint8Array(62+size),v=new DataView(b.buffer),p=new DataView(b.buffer,62);
  for(const [off,val] of [[4,0x100],[6,56],[8,0],[10,4417],[12,type],[18,2],[56,0]])v.setUint16(off,val,true);
  for(const [off,val] of [[0,0x0beef11e],[14,version],[52,b.length],[58,size]])v.setUint32(off,val,true);
  p.setUint16(6,0x025d,true);p.setUint32(8,0x544c4e4b,true);p.setUint32(24,size,true);p.setUint32(size-4,crcTelink(b.subarray(62,-4)),true);
  return b;
}
const expected = {stage:"stock-transition",source:0x8000,version:0xffffffff};
import assert from "node:assert/strict";
import {test} from "node:test";
test("CRC known vector",()=>assert.equal(crcTelink(new Uint8Array([49,50,51,52,53,54,55,56,57])),0x340bc6d9));
test("synthetic transition",()=>assert.deepEqual(validateImage(fixture(),expected),[]));
test("synthetic custom",()=>assert.deepEqual(validateImage(fixture(68,47006,123),{stage:"custom-update",version:123}),[]));
test("stage mismatch",()=>assert.ok(validateImage(fixture(),{stage:"custom-update",version:0xffffffff}).includes("image type or stage")));
test("unknown source",()=>assert.ok(validateImage(fixture(),{...expected,source:0}).includes("unverified relocation source")));
test("truncated",()=>assert.ok(validateImage(fixture().subarray(0,20),expected).length));
test("outer size",()=>{const b=fixture();new DataView(b.buffer).setUint32(52,1,true);assert.ok(validateImage(b,expected).includes("outer size"))});
test("manufacturer",()=>{const b=fixture();b[10]=0;assert.ok(validateImage(b,expected).includes("manufacturer code"))});
test("version",()=>assert.ok(validateImage(fixture(),{...expected,version:86}).includes("file version")));
test("CRC",()=>{const b=fixture();b[94]^=1;assert.ok(validateImage(b,expected).includes("Telink CRC"))});
test("inner size",()=>{const b=fixture();b[86]^=1;assert.ok(validateImage(b,expected).includes("Telink length or padding"))});
test("flag",()=>{const b=fixture();b[70]=0;assert.ok(validateImage(b,expected).includes("Telink boot flag"))});
test("overlap",()=>assert.ok(validateImage(fixture(182132),{...expected,source:0x20000}).includes("relocation overlap")));
test("nonoverlap",()=>assert.deepEqual(validateImage(fixture(182132),expected),[]));
test("sector bounds",()=>assert.ok(validateImage(fixture(0x38000+4),expected).includes("relocation overlap")));
test("slot size",()=>assert.ok(validateImage(fixture(0x40000+4,47006,123),{stage:"custom-update",version:123}).includes("slot capacity")));
