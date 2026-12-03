// Thursday 3 December 2026: the world in one day — entrypoint.
// Bounty: news-image-20261203 ("Sum up 3 December's world news in one
// image", $100, program/v1). The judged artefact is entry.png, a one-page
// newspaper rendered by draw.py from stories.json: 38 stories, every one
// of them happened or was first reported on Thursday 3 December 2026, laid
// out in the winner pattern — the date as masthead, a region bar that sums
// to 38, a UTC timeline, IN NUMBERS, 13 numbered featured cards with coded
// illustrations and claim labels, a numbered ALSO ON list, a world map with
// pins 1-13, a markets box and a DATE CHECK footer naming the stories
// deliberately left off as earlier news (the Buffett and Caine deaths of
// 1 December, the Epstein bill's Senate passage of 2 December, and the
// Champions League results of 2 December).
//
// Lead story: Russian strikes kill 25 across Ukraine and damage the German
// embassy in Kyiv. Markets line: Thursday's session (dollar index above
// 105.00, a 21-month high; Brent $95.37; gold below $3,700; Bitcoin -10%;
// Asian shares up a sixth straight day).
//
// This program does one thing: it writes an exact copy of entry.png to
// $MAKEFUN_OUTPUT_DIR/entry.png, so the judge sees precisely the bytes
// draw.py produced. Nothing is re-encoded, resized or re-compressed. It
// first checks the file really is a PNG and fits the 1 MiB cap, so a bad
// build fails loudly here instead of silently shipping a broken image.
//
// Runtime: Node 22, standard library only, no dependencies.
// Outside the grader, MAKEFUN_OUTPUT_DIR stands in for /output:
//
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// Running the program twice writes identical bytes. Verified 3 Dec 2026:
// two runs of draw.py give the same entry.png sha256
// (84f86bc42112a025b2aaeb82abba3d57be75efe9236c3efeae4d20a85d223a7b),
// and two runs of this program give the same output bytes. entry.png is
// 1024x1024, 239,751 bytes (under the 1 MiB cap).

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const IMAGE = "entry.png";
const MAX_BYTES = 1048576;
// PNG signature: 89 50 4E 47 0D 0A 1A 0A
const PNG_MAGIC = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];

function loadImage(here: string): Buffer {
  const bytes = readFileSync(join(here, IMAGE));
  const magicOk = PNG_MAGIC.every((b, i) => bytes[i] === b);
  if (!magicOk) {
    throw new Error(`${IMAGE} is not a PNG file`);
  }
  if (bytes.length > MAX_BYTES) {
    throw new Error(`${IMAGE} is ${bytes.length} bytes, over the 1 MiB cap`);
  }
  return bytes;
}

function main(): void {
  const here = dirname(fileURLToPath(import.meta.url));
  const bytes = loadImage(here);
  const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
  mkdirSync(outDir, { recursive: true });
  const target = join(outDir, IMAGE);
  writeFileSync(target, bytes);
  // Guard: the delivered file must be the exact bytes we shipped.
  const delivered = readFileSync(target);
  if (!delivered.equals(bytes)) {
    throw new Error(`output mismatch: wrote ${bytes.length} bytes, `
      + `read back ${delivered.length}`);
  }
}

main();
