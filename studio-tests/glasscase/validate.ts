import { readFileSync } from 'node:fs';
import { readSheet } from '../../packages/runtime/src/read.js';
import { rowFor } from '../../packages/runtime/src/frames.js';
const json = JSON.parse(readFileSync(new URL('./out_pal_x1/sheet.json', import.meta.url), 'utf8'));
const sheet: any = readSheet('props/glass-case-cart' as any, json);
console.log('OK rows', sheet.rows ?? sheet.atlas?.meta?.directions?.length, 'keys', Object.keys(sheet).join(','));
console.log('kind', sheet.kind, 'size', JSON.stringify(sheet.size), 'warnings', JSON.stringify(sheet.warnings));
console.log('rowFor(pi/2)=', rowFor(sheet.atlas, Math.PI / 2), 'rowFor(pi)=', rowFor(sheet.atlas, Math.PI));
