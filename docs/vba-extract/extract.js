// Excelマクロ（VBA）取り出し。.xlsm 等の中の vbaProject.bin を [MS-CFB]・[MS-OVBA] に従って読む。ブラウザ版とテストで共用。
(function (root) {
  const ENDC = 0xfffffffe, FREE = 0xffffffff, NOS = 0xffffffff;
  const u16 = (d, o) => d[o] | (d[o + 1] << 8);
  const u32 = (d, o) => (d[o] | (d[o + 1] << 8) | (d[o + 2] << 16) | (d[o + 3] << 24)) >>> 0;
  function Err(m) { const e = new Error(m); e.vba = true; return e; }

  function decompress(d) {
    if (!d.length || d[0] !== 1) throw Err("VBAの圧縮データの先頭が違います");
    const out = [];
    let pos = 1;
    while (pos + 2 <= d.length) {
      const h = u16(d, pos), size = (h & 0x0fff) + 3, comp = h & 0x8000, end = Math.min(pos + size, d.length);
      pos += 2;
      const start = out.length;
      if (!comp) { for (let i = pos; i < Math.min(pos + 4096, d.length); i++) out.push(d[i]); pos = end; continue; }
      while (pos < end) {
        const flags = d[pos++];
        for (let bit = 0; bit < 8 && pos < end; bit++) {
          if (!((flags >> bit) & 1)) { out.push(d[pos++]); continue; }
          const tok = u16(d, pos); pos += 2;
          const diff = out.length - start;
          const bits = Math.max(diff > 1 ? 32 - Math.clz32(diff - 1) : 0, 4);
          const len = (tok & (0xffff >> bits)) + 3, off = (tok >> (16 - bits)) + 1;
          const src = out.length - off;
          if (src < 0) throw Err("VBAの圧縮データが壊れています");
          for (let k = 0; k < len; k++) out.push(out[src + k]);
        }
      }
    }
    return Uint8Array.from(out);
  }

  function Cfb(d) {
    const sig = [0xd0, 0xcf, 0x11, 0xe0, 0xa1, 0xb1, 0x1a, 0xe1];
    if (!sig.every((b, i) => d[i] === b)) throw Err("OLE（複合ファイル）ではありません");
    const ss = 1 << u16(d, 0x1e), mss = 1 << u16(d, 0x20);
    const nfat = u32(d, 0x2c), firstDir = u32(d, 0x30), cutoff = u32(d, 0x38), firstMf = u32(d, 0x3c), nmf = u32(d, 0x40);
    const sec = s => d.subarray((s + 1) * ss, (s + 2) * ss);
    const words = b => { const a = []; for (let i = 0; i + 4 <= b.length; i += 4) a.push(u32(b, i)); return a; };
    let difat = []; for (let i = 0; i < 109; i++) difat.push(u32(d, 0x4c + i * 4));
    let s = u32(d, 0x44), guard = 0;
    while (s !== ENDC && s !== FREE && guard++ < 100000) { const v = words(sec(s)); difat = difat.concat(v.slice(0, -1)); s = v[v.length - 1]; }
    let fat = [];
    difat.slice(0, nfat).forEach(x => { if (x !== FREE) fat = fat.concat(words(sec(x))); });
    const chain = s0 => { const parts = [], seen = new Set(); let x = s0; while (x !== ENDC && x !== FREE && x < fat.length && !seen.has(x)) { seen.add(x); parts.push(sec(x)); x = fat[x]; } return concat(parts); };
    const dir = chain(firstDir), entries = [];
    for (let i = 0; i + 128 <= dir.length; i += 128) {
      const e = dir.subarray(i, i + 128), nlen = u16(e, 0x40);
      let name = ""; for (let k = 0; k + 1 < Math.max(nlen - 2, 0); k += 2) name += String.fromCharCode(u16(e, k));
      entries.push({ name: name, type: e[0x42], left: u32(e, 0x44), right: u32(e, 0x48), child: u32(e, 0x4c), start: u32(e, 0x74), size: u32(e, 0x78) });
    }
    const rootE = entries[0];
    const mini = rootE.start !== ENDC && rootE.start !== FREE ? chain(rootE.start) : new Uint8Array(0);
    const minifat = nmf && firstMf !== ENDC && firstMf !== FREE ? words(chain(firstMf)) : [];
    const miniChain = s0 => { const parts = [], seen = new Set(); let x = s0; while (x !== ENDC && x !== FREE && x < minifat.length && !seen.has(x)) { seen.add(x); parts.push(mini.subarray(x * mss, (x + 1) * mss)); x = minifat[x]; } return concat(parts); };
    const children = i => { const out = [], st = [entries[i].child], seen = new Set(); while (st.length) { const j = st.pop(); if (j === NOS || j >= entries.length || seen.has(j)) continue; seen.add(j); out.push(j); st.push(entries[j].left, entries[j].right); } return out; };
    const find = (base, path) => { let i = base; path.forEach(p => { const h = children(i).filter(j => entries[j].name.toUpperCase() === p.toUpperCase()); if (!h.length) throw Err("「" + path.join("/") + "」がありません"); i = h[0]; }); return i; };
    const read = (base, path) => { const e = entries[find(base, path)]; return (e.size < cutoff ? miniChain(e.start) : chain(e.start)).subarray(0, e.size); };
    const roots = () => entries.map((e, i) => i).filter(i => (entries[i].type === 1 || entries[i].type === 5) && children(i).some(j => entries[j].name.toUpperCase() === "VBA" && entries[j].type === 1));
    return { read: read, roots: roots };
  }
  function concat(parts) { let n = 0; parts.forEach(p => n += p.length); const o = new Uint8Array(n); let k = 0; parts.forEach(p => { o.set(p, k); k += p.length; }); return o; }

  function decoder(enc) { try { return new TextDecoder(enc); } catch (e) { return new TextDecoder("windows-1252"); } }
  const CP = { 932: "shift_jis", 1252: "windows-1252", 65001: "utf-8", 936: "gbk", 949: "euc-kr", 950: "big5" };
  function parseDir(d) {
    let pos = 0, cp = 1252, cur = null; const mods = [];
    while (pos + 6 <= d.length) {
      const id = u16(d, pos), size = u32(d, pos + 2); pos += 6;
      if (id === 0x0009) { pos += 6; continue; }
      const v = d.subarray(pos, pos + size); pos += size;
      if (id === 0x0003) cp = u16(v, 0);
      else if (id === 0x0019) { cur = { name: v, stream: null, offset: 0, type: "bas", uname: null, ustream: null }; mods.push(cur); }
      else if (id === 0x0047 && cur) cur.uname = new TextDecoder("utf-16le").decode(v);
      else if (id === 0x001a && cur) cur.stream = v;
      else if (id === 0x0032 && cur) cur.ustream = new TextDecoder("utf-16le").decode(v);
      else if (id === 0x0031 && cur) cur.offset = u32(v, 0);
      else if (id === 0x0022 && cur) cur.type = "cls";
      else if (id === 0x0010) break;
    }
    const dec = decoder(CP[cp] || "windows-1252");
    mods.forEach(m => { m.name = m.uname || dec.decode(m.name); m.stream = m.ustream || dec.decode(m.stream || new Uint8Array(0)); });
    return { dec: dec, modules: mods };
  }
  function extractCfb(d) {
    const c = Cfb(d), rs = c.roots();
    if (!rs.length) throw Err("マクロ（VBA）が入っていません");
    const out = [];
    rs.forEach(r => {
      const info = parseDir(decompress(c.read(r, ["VBA", "dir"])));
      info.modules.forEach(m => {
        const raw = c.read(r, ["VBA", m.stream]);
        out.push({ name: m.name, type: m.type, code: info.dec.decode(decompress(raw.subarray(m.offset))).replace(/\r\n/g, "\n") });
      });
    });
    return out;
  }
  // zip の中から vbaProject.bin を探す。inflateRaw(Uint8Array) は Promise<Uint8Array> を返す関数
  async function fromZip(d, inflateRaw) {
    let eocd = -1;
    for (let i = d.length - 22; i >= Math.max(0, d.length - 66000); i--) if (u32(d, i) === 0x06054b50) { eocd = i; break; }
    if (eocd < 0) throw Err("zipとして読めません");
    const n = u16(d, eocd + 10); let p = u32(d, eocd + 16);
    for (let k = 0; k < n; k++) {
      const method = u16(d, p + 10), csize = u32(d, p + 20), nl = u16(d, p + 28), xl = u16(d, p + 30), cl = u16(d, p + 32), lo = u32(d, p + 42);
      const name = new TextDecoder().decode(d.subarray(p + 46, p + 46 + nl));
      p += 46 + nl + xl + cl;
      if (!/vbaproject\.bin$/i.test(name)) continue;
      const ds = lo + 30 + u16(d, lo + 26) + u16(d, lo + 28), body = d.subarray(ds, ds + csize);
      return method === 0 ? body : await inflateRaw(body);
    }
    throw Err("マクロ（VBA）が入っていません（.xlsx にはマクロを入れられません）");
  }
  async function extract(d, inflateRaw) {
    if (d[0] === 0x50 && d[1] === 0x4b) return extractCfb(await fromZip(d, inflateRaw));
    return extractCfb(d);
  }
  const api = { extract: extract, decompress: decompress };
  if (typeof module !== "undefined") module.exports = api; else root.VbaExtract = api;
})(this);
