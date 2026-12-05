// Builds the B.Tech project report (GLA format) as .docx from content/*.txt, tables.js, refs.js and facts.json.
// usage: node build.js <out.docx> [pages.json]     pages.json (from paginate.py) fills the TOC and lists; without it they show "—".
// Formatting follows "Project report guidelines.pdf": A4, Times New Roman, headings 16/14 pt bold, body 12 pt, 1.5 spacing,
// justified, 1-inch margins, page numbers bottom centre, IEEE references.
const fs = require('fs'), path = require('path');
const D = require('docx');
const { Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, AlignmentType, BorderStyle, ShadingType,
  HeadingLevel, Footer, PageNumber, NumberFormat, TabStopType, LeaderType, ExternalHyperlink, LevelFormat, VerticalAlign,
  HorizontalPositionRelativeFrom, VerticalPositionRelativeFrom, TextWrappingType, TableLayoutType } = D;

const HERE = __dirname, OUT = process.argv[2] || 'report.docx';
const PAGES = process.argv[3] && fs.existsSync(process.argv[3]) ? JSON.parse(fs.readFileSync(process.argv[3])) : null;
const F = JSON.parse(fs.readFileSync(path.join(HERE, 'facts.json')));
const REFS = require('./refs.js'), TABLES = require('./tables.js');
const FONT = 'Times New Roman', TW = 9026; // text width in twips (A4 11906 - 2 x 1440)
const NAVY = '1F3B5A';

// ---------------------------------------------------------------- metadata
const TITLE = 'TriageIngest: Efficient Heterogeneous Data Ingestion for Retrieval-Augmented Generation';
const SUBTITLE = 'Budget-Aware, Page-Level Routing Between Extraction Paths';
const TEAM = [['Aditya Jain', '12515800004'], ['Aditya Srivastava', '12515800005'], ['Aekta Goley', '12515800006'], ['Aastha Yadav', '12515800002']];
const MENTOR = 'Ms. Chhavi Bajpai', MENTOR_DES = 'Assistant Professor';
const DEPT = 'Department of Computer Engineering & Applications';
const REPO = 'https://github.com/adi-codeartist001/TriageIngest';

// ---------------------------------------------------------------- facts + citations
function fact(s) {
  return s.replace(/\{\{([^}]+)\}\}/g, (_, k) => { if (!(k in F)) throw new Error('unknown fact ' + k); return F[k]; });
}
const citeOrder = [];
function citeNum(k) { if (!REFS[k]) throw new Error('unknown ref ' + k); if (!citeOrder.includes(k)) citeOrder.push(k); return citeOrder.indexOf(k) + 1; }
function cites(s) {
  return s.replace(/\[(@[^\]]+)\]/g, (_, body) => {
    const ns = [...new Set(body.split(';').map(x => citeNum(x.trim().replace(/^@/, ''))))].sort((a, b) => a - b);
    const out = []; let i = 0;
    while (i < ns.length) { let j = i; while (j + 1 < ns.length && ns[j + 1] === ns[j] + 1) j++;
      if (j - i >= 2) out.push(`[${ns[i]}]–[${ns[j]}]`); else for (let k = i; k <= j; k++) out.push(`[${ns[k]}]`); i = j + 1; }
    return out.join(', ');
  });
}

// ---------------------------------------------------------------- labels (figures, tables, equations) numbered per chapter
const LABELS = {}; const FIGS = [], TABS = [];
function scanLabels(chapters) {
  chapters.forEach((txt, ci) => {
    let nf = 0, nt = 0, ne = 0; const ch = ci + 1;
    for (const line of txt.split('\n')) {
      let m;
      if ((m = line.match(/^\[\[FIG:([^|]+)\|([^|]+)\|([^|]+)\|(.+)\]\]$/))) { nf++; LABELS['fig:' + m[1]] = `Figure ${ch}.${nf}`; FIGS.push({ id: m[1], num: `${ch}.${nf}`, cap: m[4] }); }
      else if ((m = line.match(/^\[\[TAB:([^\]]+)\]\]$/))) { nt++; LABELS['tab:' + m[1]] = `Table ${ch}.${nt}`; TABS.push({ id: m[1], num: `${ch}.${nt}`, cap: TABLES[m[1]].caption }); }
      else if ((m = line.match(/^\[\[EQ:([^|]+)\|(.+)\]\]$/))) { ne++; LABELS['eq:' + m[1]] = `(${ch}.${ne})`; }
    }
  });
}
function refs(s) { return s.replace(/@((?:fig|tab|eq):[A-Za-z0-9_]+)/g, (_, k) => { if (!LABELS[k]) throw new Error('unknown label ' + k); return LABELS[k]; }); }
const prep = s => refs(cites(fact(s)));

// ---------------------------------------------------------------- inline runs: **bold**, *italic*, `code`, _{sub}, ^{sup}, URLs
function runs(text, o = {}) {
  const size = o.size || 24, out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|_\{[^}]+\}|\^\{[^}]+\}|https?:\/\/[^\s)]+[^\s).,;])/g;
  let last = 0, m;
  const base = { font: o.font || FONT, size, bold: o.bold, italics: o.italics, color: o.color };
  const push = (t, extra = {}) => { if (t) out.push(new TextRun({ ...base, ...extra, text: t })); };
  while ((m = re.exec(text))) {
    push(text.slice(last, m.index)); const t = m[0];
    if (t.startsWith('**')) push(t.slice(2, -2), { bold: true });
    else if (t.startsWith('`')) push(t.slice(1, -1), { font: 'Courier New', size: size - 2 });
    else if (t.startsWith('_{')) push(t.slice(2, -1), { subScript: true });
    else if (t.startsWith('^{')) push(t.slice(2, -1), { superScript: true });
    else if (t.startsWith('http')) out.push(new ExternalHyperlink({ link: t, children: [new TextRun({ ...base, text: t, color: '1F4E99', underline: {} })] }));
    else push(t.slice(1, -1), { italics: true });
    last = m.index + t.length;
  }
  push(text.slice(last)); return out;
}
const P = (text, o = {}) => new Paragraph({
  alignment: o.align || AlignmentType.JUSTIFIED, spacing: { line: o.line || 360, before: o.before || 0, after: o.after === undefined ? 120 : o.after },
  keepNext: o.keepNext, indent: o.indent, pageBreakBefore: o.pageBreakBefore, children: runs(text, o),
});
const C = (text, o = {}) => P(text, { ...o, align: AlignmentType.CENTER });
const blank = (n = 1, line = 360) => Array.from({ length: n }, () => new Paragraph({ spacing: { line, after: 0 }, children: [] }));

// ---------------------------------------------------------------- images
function pngSize(f) { const b = fs.readFileSync(f); return [b.readUInt32BE(16), b.readUInt32BE(20)]; }
function img(file, widthIn, o = {}) {
  const f = path.join(HERE, file); const [w, h] = pngSize(f); const W = Math.round(widthIn * 96), H = Math.round(W * h / w);
  return new ImageRun({ type: 'png', data: fs.readFileSync(f), transformation: { width: W, height: H }, ...o });
}

// ---------------------------------------------------------------- tables
const border = { style: BorderStyle.SINGLE, size: 4, color: 'A6A6A6' };
const borders = { top: border, bottom: border, left: border, right: border };
function cellPara(text, o) {
  return new Paragraph({ alignment: o.align, keepNext: o.keepNext, spacing: { line: 250, after: 0, before: 0 }, children: runs(prep(text), { size: o.size, bold: o.bold, color: o.color }) });
}
function table(id) {
  const t = TABLES[id]; const sz = Math.round((t.size || 10) * 2); const cw = t.widths.map(x => Math.round(x * 1440));
  const scale = TW / cw.reduce((a, b) => a + b, 0); const cols = cw.map(x => Math.floor(x * Math.min(scale, 1)));
  const total = cols.reduce((a, b) => a + b, 0);
  const al = i => ({ left: AlignmentType.LEFT, center: AlignmentType.CENTER }[(t.align || [])[i] || 'left']);
  const keep = t.keep !== undefined ? t.keep : t.rows.length <= 11;   // small tables stay on one page, together with their caption
  const mk = (cells, head) => new TableRow({ tableHeader: head, cantSplit: true, children: cells.map((c, i) => new TableCell({
    width: { size: cols[i], type: WidthType.DXA }, borders, verticalAlign: VerticalAlign.CENTER,
    margins: { top: 30, bottom: 30, left: 80, right: 80 },
    shading: head ? { fill: NAVY, type: ShadingType.CLEAR, color: 'auto' } : undefined,
    children: [cellPara(c, { size: sz, bold: head, keepNext: keep, color: head ? 'FFFFFF' : undefined, align: head ? AlignmentType.CENTER : al(i) })] })) });
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: cols, alignment: AlignmentType.CENTER, layout: TableLayoutType.FIXED,
    rows: [mk(t.header, true), ...t.rows.map(r => mk(r, false))] });
}
const caption = (txt) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { line: 276, before: 100, after: 240 },
  children: runs(prep(txt), { size: 22, bold: true, italics: true }) });

// ---------------------------------------------------------------- equations
function equation(label, text) {
  const segs = []; const re = /(_\{[^}]+\}|\^\{[^}]+\})/g; let last = 0, m;
  const addNormal = s => s.split(/\b(max|subject to|where)\b/).forEach((x, i) => { if (x) segs.push(new TextRun({ text: x, font: FONT, size: 24, italics: i % 2 === 0 })); });
  while ((m = re.exec(text))) { addNormal(text.slice(last, m.index)); const t = m[0];
    segs.push(new TextRun({ text: t.slice(2, -1), font: FONT, size: 24, italics: true, subScript: t[0] === '_', superScript: t[0] === '^' })); last = m.index + t.length; }
  addNormal(text.slice(last));
  return new Paragraph({ tabStops: [{ type: TabStopType.CENTER, position: Math.round(TW / 2) }, { type: TabStopType.RIGHT, position: TW }],
    spacing: { line: 360, before: 60, after: 120 }, children: [new TextRun({ text: '\t', font: FONT }), ...segs, new TextRun({ text: '\t' + LABELS['eq:' + label], font: FONT, size: 24 })] });
}

// ---------------------------------------------------------------- body parser
const HEADS = [];
function body(txt, chapterIdx) {
  const out = []; const lines = txt.split('\n'); let buf = [];
  const flush = () => { if (buf.length) { out.push(P(prep(buf.join(' ')))); buf = []; } };
  for (const raw of lines) {
    const line = raw.trimEnd(); let m;
    if (!line.trim()) { flush(); continue; }
    if ((m = line.match(/^# (.+)$/))) { flush(); HEADS.push({ lvl: 1, text: m[1] });
      out.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: chapterIdx > 0, children: [new TextRun({ text: m[1], font: FONT, size: 32, bold: true })] })); continue; }
    if ((m = line.match(/^## (.+)$/))) { flush(); HEADS.push({ lvl: 2, text: m[1] });
      out.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: m[1], font: FONT, size: 28, bold: true })] })); continue; }
    if ((m = line.match(/^### (.+)$/))) { flush(); HEADS.push({ lvl: 3, text: m[1] });
      out.push(new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun({ text: m[1], font: FONT, size: 24, bold: true })] })); continue; }
    if ((m = line.match(/^- (.+)$/))) { flush(); out.push(new Paragraph({ numbering: { reference: 'bullets', level: 0 }, alignment: AlignmentType.JUSTIFIED,
      spacing: { line: 360, after: 80 }, children: runs(prep(m[1])) })); continue; }
    if ((m = line.match(/^\[\[FIG:([^|]+)\|([^|]+)\|([^|]+)\|(.+)\]\]$/))) { flush();
      out.push(new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 0, line: 240 }, children: [img('figs/' + m[2], parseFloat(m[3]))] }));
      out.push(caption(`${LABELS['fig:' + m[1]]}: ${m[4]}`)); continue; }
    if ((m = line.match(/^\[\[TAB:([^\]]+)\]\]$/))) { flush(); out.push(table(m[1])); out.push(caption(`${LABELS['tab:' + m[1]]}: ${TABLES[m[1]].caption}`)); continue; }
    if ((m = line.match(/^\[\[EQ:([^|]+)\|(.+)\]\]$/))) { flush(); out.push(equation(m[1], m[2])); continue; }
    buf.push(line.trim());
  }
  flush(); return out;
}

// ---------------------------------------------------------------- front matter
const pg = (k) => (PAGES && PAGES[k] !== undefined) ? String(PAGES[k]) : '—';
function titlePage() {
  return [
    C('B.Tech CSE (Hons.) (II YEAR – III SEM) (2026-27)', { bold: true, size: 24, after: 0 }),
    C(DEPT.toUpperCase(), { bold: true, size: 24, after: 0 }),
    ...blank(2),
    C(TITLE.toUpperCase(), { bold: true, size: 30, line: 320, after: 120 }),
    C(SUBTITLE, { italics: true, size: 26, after: 240 }),
    C('A Project Report submitted in partial fulfilment of the requirements for the award of the degree of', { italics: true, size: 24, after: 0, line: 300 }),
    C('Bachelor of Technology', { bold: true, italics: true, size: 26, after: 0 }),
    C('in', { italics: true, size: 24, after: 0 }),
    C('Computer Science and Engineering (Hons.)', { bold: true, italics: true, size: 26, after: 280 }),
    C('Submitted by:', { bold: true, size: 24, after: 60 }),
    teamTable(),
    ...blank(1),
    C('Under the Guidance of:', { bold: true, size: 24, after: 0 }),
    C(MENTOR, { bold: true, size: 24, after: 0 }),
    C(`${MENTOR_DES}, ${DEPT}`, { size: 24, after: 240 }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 }, children: [img('brand/cover-000.png', 2.2)] }),
    C('GLA University, Mathura', { bold: true, size: 26, after: 0 }),
    C('Academic Session 2026–27', { size: 24, after: 0 }),
  ];
}
function teamTable() {
  const nb = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' }; const nbs = { top: nb, bottom: nb, left: nb, right: nb };
  const w = [3400, 2600];
  const row = (a, b, bold) => new TableRow({ children: [a, b].map((t, i) => new TableCell({ width: { size: w[i], type: WidthType.DXA }, borders: nbs,
    children: [new Paragraph({ alignment: i ? AlignmentType.LEFT : AlignmentType.LEFT, spacing: { line: 300, after: 0 }, children: [new TextRun({ text: t, font: FONT, size: 24, bold })] })] })) });
  return new Table({ alignment: AlignmentType.CENTER, width: { size: 6000, type: WidthType.DXA }, columnWidths: w,
    rows: [row('Name', 'University Roll No.', true), ...TEAM.map(([n, r]) => row(n, r, false))] });
}
function certificatePage() {
  const names = TEAM.map(([n, r]) => `${n} (${r})`);
  const who = names.slice(0, -1).join(', ') + ' and ' + names[names.length - 1];
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 0 }, children: [img('brand/cover-000.png', 1.75),
      img('brand/watermark_light.png', 6.0, { floating: { horizontalPosition: { relative: HorizontalPositionRelativeFrom.PAGE, align: 'center' },
        verticalPosition: { relative: VerticalPositionRelativeFrom.PAGE, offset: 3300000 }, behindDocument: true, wrap: { type: TextWrappingType.NONE } } })] }),
    C(DEPT, { bold: true, size: 28, after: 0, line: 300 }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 300 }, border: { bottom: { style: BorderStyle.SINGLE, size: 12, color: '000000', space: 6 } },
      children: [new TextRun({ text: 'GLA University, Mathura', font: FONT, size: 28, bold: true })] }),
    C('CERTIFICATE', { bold: true, size: 32, after: 360 }),
    P(`This is to certify that the project report entitled "${TITLE}", which is being submitted by ${who}, in partial fulfilment of the requirement for the award of the degree "B.Tech CSE (Hons)", to the ${DEPT} of GLA University, Mathura, is the record of the candidates' own work carried out by them under my supervision in the session 2026-27.`, { line: 360 }),
    ...blank(1),
    P('Number of meetings with the mentor: ____________', { align: AlignmentType.LEFT }),
    ...blank(3),
    P('Signature: ______________________          Date: ______________', { align: AlignmentType.LEFT, after: 240 }),
    P(MENTOR, { bold: true, align: AlignmentType.LEFT, after: 0 }),
    P('Project Mentor', { align: AlignmentType.LEFT, after: 0 }),
    P(MENTOR_DES, { align: AlignmentType.LEFT, after: 0 }),
    P('GLA University, Mathura', { align: AlignmentType.LEFT, after: 0 }),
  ];
}
function declarationPage() {
  const nb = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' }; const nbs = { top: nb, bottom: nb, left: nb, right: nb };
  const cell = ([n, r]) => new TableCell({ width: { size: 4513, type: WidthType.DXA }, borders: nbs, margins: { top: 120, bottom: 240 }, children: [
    ['Sign: ____________________', false], [`Name: ${n}`, true], [`Univ. Roll No.: ${r}`, false], ['Course: B.Tech CSE (Hons.)', false]].map(([t, b]) =>
    new Paragraph({ spacing: { line: 300, after: 0 }, children: [new TextRun({ text: t, font: FONT, size: 24, bold: b })] })) });
  return [
    C('DECLARATION', { bold: true, size: 32, after: 360, pageBreakBefore: false }),
    P(`We hereby declare that the work presented in this project report entitled "${TITLE}", submitted in partial fulfilment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering (Hons.) to the ${DEPT}, GLA University, Mathura, is an authentic record of our own work carried out under the guidance of our mentor, ${MENTOR}.`),
    P('The contents of this report, in full or in parts, have not been submitted to any other institute or university for the award of any degree or diploma. Wherever the work of others has been used, it has been acknowledged and cited.'),
    ...blank(2),
    new Table({ width: { size: TW, type: WidthType.DXA }, columnWidths: [4513, 4513], rows: [
      new TableRow({ children: [cell(TEAM[0]), cell(TEAM[1])] }), new TableRow({ children: [cell(TEAM[2]), cell(TEAM[3])] })] }),
    ...blank(1),
    P('Date: ______________          Place: GLA University, Mathura', { align: AlignmentType.LEFT }),
  ];
}
function acknowledgementPage() {
  return [
    C('ACKNOWLEDGEMENT', { bold: true, size: 32, after: 360, pageBreakBefore: true }),
    P(`We would like to thank our project mentor, ${MENTOR}, ${MENTOR_DES}, for her guidance throughout this project. Her questions about how we would measure each claim, and her insistence on keeping the evaluation honest, shaped both the experiments and this report.`),
    P(`We sincerely thank Dr. Ruby Panwar for her guidance and encouragement during the project, and Sandeep Rathore, Head of the ${DEPT}, for his support and for the facilities provided by the department.`),
    P(`We are grateful to the ${DEPT} and to GLA University, Mathura, for the academic environment and the resources that made this work possible, and to the faculty members whose feedback during the reviews helped us sharpen the problem statement.`),
    P('We also thank the authors of OHR-Bench for releasing their documents and annotations under an open licence, and the maintainers of PyMuPDF, Tesseract, scikit-learn and the other open-source tools on which our implementation is built.'),
    P('Finally, we thank our families and friends for their patience and support during the many evenings this project took.'),
    ...blank(2),
    ...TEAM.map(([n, r]) => P(`${n} (${r})`, { bold: true, align: AlignmentType.LEFT, after: 0 })),
  ];
}
function abstractPage() {
  const txt = fs.readFileSync(path.join(HERE, 'content/abstract.txt'), 'utf8').trim().split(/\n\s*\n/);
  return [C('ABSTRACT', { bold: true, size: 32, after: 360, pageBreakBefore: true }), ...txt.map((p, i) => P(prep(p), { before: i ? 120 : 0 }))];
}
const leaderPara = (text, num, o = {}) => new Paragraph({ tabStops: [{ type: TabStopType.RIGHT, position: TW, leader: LeaderType.DOT }],
  spacing: { line: o.line || 300, after: o.after || 40, before: o.before || 0 }, indent: o.indent ? { left: o.indent } : undefined,
  children: [new TextRun({ text, font: FONT, size: o.size || 24, bold: o.bold }), new TextRun({ text: '\t' + num, font: FONT, size: o.size || 24, bold: o.bold })] });
function tocPage() {
  const out = [C('TABLE OF CONTENTS', { bold: true, size: 32, after: 300, pageBreakBefore: true })];
  for (const [t, k] of [['Certificate', 'front:Certificate'], ['Declaration', 'front:Declaration'], ['Acknowledgement', 'front:Acknowledgement'], ['Abstract', 'front:Abstract'], ['List of Figures and Tables', 'front:Lists']])
    out.push(leaderPara(t, pg(k), { bold: true, line: 250, after: 10 }));
  for (const h of HEADS.filter(h => h.lvl <= 2)) out.push(leaderPara(h.text, pg('head:' + h.text), h.lvl === 1 ? { bold: true, before: 60, line: 250, after: 10 } : { indent: 400, line: 250, after: 10 }));
  out.push(leaderPara('REFERENCES', pg('head:REFERENCES'), { bold: true, before: 60, line: 250 }));
  return out;
}
function listsPage() {
  const out = [C('LIST OF FIGURES', { bold: true, size: 32, after: 240, pageBreakBefore: true })];
  const short = s => prep(s).replace(/\[\d+\](–\[\d+\])?(, \[\d+\])*/g, '').split(/[:;(]/)[0].replace(/\s+$/, '');
  for (const f of FIGS) out.push(leaderPara(`Figure ${f.num}: ${short(f.cap)}`, pg('fig:' + f.num), { size: 22, line: 276 }));
  out.push(C('LIST OF TABLES', { bold: true, size: 32, before: 360, after: 240 }));
  for (const t of TABS) out.push(leaderPara(`Table ${t.num}: ${short(t.cap)}`, pg('tab:' + t.num), { size: 22, line: 276 }));
  return out;
}
function referencesSection() {
  const out = [new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun({ text: 'REFERENCES', font: FONT, size: 32, bold: true })] })];
  citeOrder.forEach((k, i) => {
    const r = REFS[k];
    out.push(new Paragraph({ alignment: AlignmentType.LEFT, spacing: { line: 276, after: 100 }, indent: { left: 560, hanging: 560 }, tabStops: [{ type: TabStopType.LEFT, position: 560 }],
      children: [new TextRun({ text: `[${i + 1}]\t`, font: FONT, size: 22 }), ...runs(r.t, { size: 22 }), new TextRun({ text: ' [Online]. Available: ', font: FONT, size: 22 }),
        new ExternalHyperlink({ link: r.url, children: [new TextRun({ text: r.url, font: FONT, size: 22, color: '1F4E99', underline: {} })] })] }));
  });
  return out;
}

// ---------------------------------------------------------------- assemble
const chapters = ['ch1', 'ch2', 'ch3', 'ch4', 'ch5'].map(c => fs.readFileSync(path.join(HERE, 'content', c + '.txt'), 'utf8'));
scanLabels(chapters);
const bodyKids = chapters.flatMap((t, i) => body(t, i));
const refKids = referencesSection();               // after the body, so citations are numbered in order of appearance
const unused = Object.keys(REFS).filter(k => !citeOrder.includes(k)); if (unused.length) console.warn('uncited refs:', unused.join(', '));

const pageNumFooter = new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 22 })] })] });
const certFooter = new Footer({ children: [new Paragraph({ children: [img('brand/cert-004.png', 8.1, { floating: {
  horizontalPosition: { relative: HorizontalPositionRelativeFrom.PAGE, offset: 50000 }, verticalPosition: { relative: VerticalPositionRelativeFrom.PAGE, offset: 10050000 },
  wrap: { type: TextWrappingType.NONE }, behindDocument: true } })] })] });
const page = { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440, footer: 600 } };

const doc = new Document({
  creator: 'TriageIngest team', title: TITLE, description: 'B.Tech project report',
  styles: {
    default: { document: { run: { font: FONT, size: 24 }, paragraph: { spacing: { line: 360 } } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 32, bold: true, color: '000000' },
        paragraph: { spacing: { before: 0, after: 300, line: 360 }, keepNext: true, keepLines: true, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 28, bold: true, color: '000000' },
        paragraph: { spacing: { before: 240, after: 120, line: 360 }, keepNext: true, keepLines: true, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: FONT, size: 24, bold: true, color: '000000' },
        paragraph: { spacing: { before: 180, after: 80, line: 360 }, keepNext: true, keepLines: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [{ reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT,
    style: { paragraph: { indent: { left: 560, hanging: 300 } } } }] }] },
  sections: [
    { properties: { page: { ...page, pageNumbers: { start: 1, formatType: NumberFormat.LOWER_ROMAN } } }, children: titlePage() },
    { properties: { page: { ...page, pageNumbers: { formatType: NumberFormat.LOWER_ROMAN } } }, footers: { default: certFooter }, children: certificatePage() },
    { properties: { page: { ...page, pageNumbers: { formatType: NumberFormat.LOWER_ROMAN } } }, footers: { default: pageNumFooter },
      children: [...declarationPage(), ...acknowledgementPage(), ...abstractPage(), ...tocPage(), ...listsPage()] },
    { properties: { page: { ...page, pageNumbers: { start: 1, formatType: NumberFormat.DECIMAL } } }, footers: { default: pageNumFooter }, children: [...bodyKids, ...refKids] },
  ],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync(OUT, b); fs.writeFileSync(OUT.replace(/\.docx$/, '.labels.json'), JSON.stringify({ heads: HEADS, figs: FIGS, tabs: TABS, cites: citeOrder }, null, 1)); console.log('wrote', OUT, '| refs cited:', citeOrder.length, '| figs', FIGS.length, '| tables', TABS.length); });
