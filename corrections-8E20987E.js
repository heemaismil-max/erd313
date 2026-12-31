import { b as Nav } from "./chunk-59355C49.js";
import { a as LECTURES, p as QUESTIONS } from "./chunk-1398E23B.js";
import "./chunk-51E3B7CF.js";
import { a as Page, c as Section } from "./chunk-4CCF64DB.js";
import { b as interop, c as reactModule, d as jsxModule } from "./chunk-038A60BB.js";
var React = interop(reactModule(), 1);
var jsx = interop(jsxModule(), 1);

/** One line of the coverage block: a label, the number, and what is missing. */
function CoverageLine({ label, have, total, missing, note }) {
  let pct = total ? (have >= total ? 100 : Math.min(99, Math.floor((100 * have) / total))) : 0;
  return (0, jsx.jsxs)("p", {
    className: "cov-line",
    children: [
      (0, jsx.jsx)("b", { children: label }),
      " ",
      `${have} of ${total} (${pct}%)`,
      missing > 0 && ` \xB7 ${missing} missing`,
      note && (0, jsx.jsx)("span", { className: "cov-note", children: ` \xB7 ${note}` }),
    ],
  });
}

/**
 * What the bank does and does not carry yet. The numbers come from
 * data/coverage.json, which scripts/build_index.py writes from the same
 * lecture files the site loads, so this page cannot drift from the data.
 * If the file cannot be read the section says so instead of guessing.
 */
function Coverage() {
  let [cov, setCov] = React.default.useState(null);
  let [failed, setFailed] = React.default.useState(!1);
  React.default.useEffect(() => {
    let alive = true;
    fetch("./data/coverage.json")
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error("no coverage"))))
      .then((j) => {
        if (alive) setCov(j);
      })
      .catch(() => {
        if (alive) setFailed(!0);
      });
    return () => {
      alive = !1;
    };
  }, []);
  if (failed)
    return (0, jsx.jsx)("p", {
      className: "note",
      children: "The coverage file could not be read, so this section is empty.",
    });
  if (!cov)
    return (0, jsx.jsx)("p", { className: "note", children: "Reading the coverage report\u2026" });
  let t = cov.totals || {},
    c = cov.counts || {},
    entries = c.entries || t.mcq + t.written,
    mcq = t.mcq || 0,
    written = t.written || 0;
  return (0, jsx.jsxs)(jsx.Fragment, {
    children: [
      (0, jsx.jsxs)("p", {
        className: "note",
        children: [
          `${entries} questions in all`,
          c.unique ? ` (${c.unique} unique; ${c.repeats} repeated prompts, kept in every place they appeared)` : "",
          ` \xB7 ${c.gradable || entries} in practice: ${mcq} multiple choice + ${written} written.`,
        ],
      }),
      (0, jsx.jsx)(CoverageLine, {
        label: "Explanations:",
        have: t.withExplanation || 0,
        total: entries,
        missing: (t.mcqWithoutExplanation || 0) + (t.writtenWithoutExplanation || 0),
        note: `${t.mcqWithoutExplanation || 0} multiple choice, ${t.writtenWithoutExplanation || 0} written`,
      }),
      (0, jsx.jsx)(CoverageLine, {
        label: "Arabic:",
        have: t.withArabic || 0,
        total: entries,
        missing: (t.mcqWithoutArabic || 0) + (t.writtenWithoutArabic || 0),
        note: ` ${t.mcqWithoutArabic || 0} multiple choice, ${t.writtenWithoutArabic || 0} written`,
      }),
      (0, jsx.jsx)("p", {
        className: "note",
        children:
          "A question with no explanation yet says so where you answer it, and carries a link to send one in. Nothing here is filled in by guesswork.",
      }),
    ],
  });
}

function CorrectionsPage({ go }) {
  let rows = React.default.useMemo(
      () => QUESTIONS.filter((q) => q.alert || q.correction || q.alertText),
      [],
    ),
    withText = rows.filter((q) => q.alertText || q.correction);
  return (0, jsx.jsxs)(Page, {
    children: [
      (0, jsx.jsx)(Nav, {}),
      (0, jsx.jsxs)(Section, {
        label: "What the question bank covers",
        children: [(0, jsx.jsx)(Coverage, {})],
      }),
      (0, jsx.jsxs)(Section, {
        label: "Corrections and the doctor's notes",
        children: [
          (0, jsx.jsxs)("p", {
            className: "note",
            children: [
              "Every question where the compilation marks a correction, or where the doctor left a note. ",
              rows.length === 0
                ? "There are none in this build."
                : withText.length === rows.length
                  ? `${rows.length} in all, each with the text of the correction or the note.`
                  : `${withText.length} of the ${rows.length} carry text; the rest are marked in the source but say nothing.`,
            ],
          }),
          rows.map((q) => {
            let lecture = LECTURES.find((l) => l.id === q.p);
            return (0, jsx.jsxs)(
              "div",
              {
                className: "corr",
                children: [
                  (0, jsx.jsxs)("button", {
                    type: "button",
                    className: "corr-head",
                    onClick: () => go(`/l/${q.p}?tab=questions&q=${q.n}`),
                    children: [
                      (0, jsx.jsxs)("span", {
                        className: "corr-where",
                        children: [
                          lecture ? `Lecture ${lecture.num} \xB7 ${lecture.title}` : q.p,
                          " \xB7 Q",
                          q.n,
                        ],
                      }),
                      (0, jsx.jsx)("span", { className: "corr-open", children: "Open \u203A" }),
                    ],
                  }),
                  q.prompt && (0, jsx.jsx)("p", { className: "corr-stem", children: q.prompt }),
                  q.correction &&
                    (0, jsx.jsxs)("p", {
                      className: "corr-line",
                      children: [(0, jsx.jsx)("b", { children: "Correction:" }), " ", q.correction],
                    }),
                  q.alertText &&
                    (0, jsx.jsx)("p", {
                      className: "alert-quote",
                      lang: "ar",
                      dir: "rtl",
                      children: q.alertText,
                    }),
                  !q.correction &&
                    !q.alertText &&
                    (0, jsx.jsx)("p", {
                      className: "note",
                      children: "Marked in the source, with no text of its own.",
                    }),
                ],
              },
              q.n,
            );
          }),
        ],
      }),
    ],
  });
}
export { CorrectionsPage as CorrectionsPage };
