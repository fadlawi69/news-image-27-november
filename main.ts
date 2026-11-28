// Entry program for make.fun competition news-image-20261127
// ("Sum up 27 November's world news in one image").
//
// The picture itself -- an original editorial front page of Friday
// 27 November 2026, drawn programmatically (see generate.py) -- ships in
// this repository as entry.png. This program's job is to deliver those
// exact bytes to the grader: it copies entry.png to the output directory
// as entry.png, after checking the file still satisfies the gate
// (a whole PNG, at most 1 MiB). It runs offline and writes the same
// bytes on every run.
//
// Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
// /output:   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, readFileSync, statSync } from "node:fs";
import { join } from "node:path";

const MAX_BYTES = 1_048_576; // the gate's 1 MiB cap
const PNG_SIGNATURE = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

const source = new URL("./entry.png", import.meta.url);
const size = statSync(source).size;
if (size > MAX_BYTES) {
  throw new Error(`entry.png is ${size} bytes, over the 1 MiB gate cap`);
}
const head = readFileSync(source).subarray(0, PNG_SIGNATURE.length);
if (!PNG_SIGNATURE.every((byte, i) => head[i] === byte)) {
  throw new Error("entry.png does not start with the PNG signature");
}

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
copyFileSync(source, join(outDir, "entry.png"));
