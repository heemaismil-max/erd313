import { b as interop, c as reactModule, d as jsxModule } from "./chunk-038A60BB.js";
import { v as SUPABASE_URL, w as SUPABASE_ANON } from "./chunk-QROIXKKI.js";
import { a as Page, b as Header, c as Group, e as Button } from "./chunk-4CCF64DB.js";
import { b as Nav } from "./chunk-59355C49.js";

var React = interop(reactModule(), 1);
var jsx = interop(jsxModule(), 1);

/**
 * Wrong-answer reports.
 *
 * A student taps "Report a wrong answer" on a question, types what looks wrong,
 * and it is stored in the site's own database. No account is needed: the insert
 * goes through submit_answer_report(), which the anonymous role is allowed to
 * call and nothing else. Reading them back is the owner's only, and that is
 * decided in the database by the email allowlist in public.owner_emails, not by
 * this file and not by hiding the page.
 *
 * Nothing about the student is stored: no id, no email, no device, no address.
 * Only the question, what they typed, and when.
 */

var REST = SUPABASE_URL + "/rest/v1";

function plainError(status, body) {
  var code = String((body && (body.code || body.error_code)) || "");
  var message = String((body && (body.message || body.msg || body.error_description)) || "");
  if (/^PGRST/.test(code) || /permission denied|row-level security|violates|syntax error|does not exist|relation "/i.test(message)) {
    return "The report did not reach the site just now. Try again in a moment.";
  }
  if (status === 401 || status === 403) return "The site would not take the report. Try again in a moment.";
  if (status === 429) return "Too many reports just now. Wait a minute and try again.";
  if (status >= 500) return "The site had a problem of its own just now. Try again in a minute.";
  return message || "The report did not reach the site just now. Try again in a moment.";
}

async function request(path, options) {
  var opts = options || {};
  var controller = typeof AbortController !== "undefined" ? new AbortController() : null;
  var timer = controller ? setTimeout(function () { controller.abort(); }, opts.timeoutMs || 20000) : null;
  var headers = { apikey: SUPABASE_ANON, Authorization: "Bearer " + (opts.token || SUPABASE_ANON) };
  if (opts.body !== undefined) headers["Content-Type"] = "application/json";
  if (opts.prefer) headers.Prefer = opts.prefer;
  var response;
  try {
    response = await fetch(REST + path, {
      method: opts.method || "GET",
      headers: headers,
      body: opts.body === undefined ? undefined : JSON.stringify(opts.body),
      signal: controller ? controller.signal : undefined,
      credentials: "omit",
      cache: "no-store",
    });
  } catch (error) {
    var offline = typeof navigator !== "undefined" && navigator.onLine === false;
    throw new Error(
      offline
        ? "This phone is offline, so the report was not sent."
        : "The report did not reach the site. Check the connection and try again."
    );
  } finally {
    if (timer) clearTimeout(timer);
  }
  var text = await response.text();
  var data = null;
  if (text) {
    try {
      data = JSON.parse(text);
    } catch (error) {
      data = null;
    }
  }
  if (!response.ok) throw new Error(plainError(response.status, data));
  return data;
}

export function submitReport(report) {
  return request("/rpc/submit_answer_report", { method: "POST", body: report });
}

export function amIOwner(token) {
  return request("/rpc/is_site_owner", { method: "POST", body: {}, token: token });
}

export function listReports(token) {
  return request(
    "/answer_reports?select=id,lecture_id,lecture_num,lecture_title,subject,question_no,question_text,message,page,status,created_at,handled_at&order=created_at.desc&limit=300",
    { token: token }
  );
}

export function markReport(token, id, done) {
  return request("/answer_reports?id=eq." + encodeURIComponent(id), {
    method: "PATCH",
    body: { status: done ? "done" : "new" },
    token: token,
    prefer: "return=representation",
  });
}

/**
 * The lecture list is a heavy file and only the report control needs it, so it is
 * pulled in the first time someone actually sends a report, not on every page.
 */
var lectureCache = null;
function loadLectures() {
  if (lectureCache) return Promise.resolve(lectureCache);
  return import("./chunk-238EEBAD.js")
    .then(function (mod) {
      lectureCache = (mod && mod.a) || [];
      return lectureCache;
    })
    .catch(function () {
      return [];
    });
}

function lectureFor(list, id) {
  return (list || []).filter(function (item) { return item.id === id; })[0] || null;
}

function reportBody(lectures, lecture, q) {
  var found = lectureFor(lectures, lecture) || {};
  var prompt = String((q && (q.prompt || q.ar)) || "");
  return {
    p_lecture_id: String(lecture || ""),
    p_lecture_num: found.num ? String(found.num) : null,
    p_lecture_title: found.title || null,
    p_subject: found.subject || null,
    p_question_no: q && Number.isFinite(Number(q.n)) ? Number(q.n) : null,
    p_question_text: prompt ? prompt.slice(0, 600) : null,
    p_page: "l/" + String(lecture || "") + (q && q.n ? "?tab=questions&q=" + q.n : ""),
  };
}

/** The control on a question. Opens a small form, sends, and says plainly what happened. */
export function ReportControl(props) {
  var lecture = props.lecture;
  var q = props.q;
  var [open, setOpen] = React.default.useState(false);
  var [text, setText] = React.default.useState("");
  var [state, setState] = React.default.useState("idle");
  var [error, setError] = React.default.useState("");

  var send = async function () {
    if (state === "sending") return;
    if (text.trim().length < 5) {
      setError("Write a little more about what looks wrong.");
      return;
    }
    setState("sending");
    setError("");
    try {
      var lectures = await loadLectures();
      var body = reportBody(lectures, lecture, q);
      body.p_message = text;
      await submitReport(body);
      setState("sent");
      setText("");
    } catch (failure) {
      setState("idle");
      setError(failure && failure.message ? failure.message : "The report did not reach the site. Try again in a moment.");
    }
  };

  if (state === "sent") {
    return (0, jsx.jsxs)("div", {
      className: "report-sent",
      role: "status",
      "aria-live": "polite",
      children: [
        (0, jsx.jsx)("p", { className: "report-sent-line", children: "Sent. Thank you. It is with the site's owner now." }),
        (0, jsx.jsx)("button", {
          type: "button",
          className: "linkbtn",
          onClick: function () { setState("idle"); setOpen(false); },
          children: "Close",
        }),
      ],
    });
  }

  if (!open) {
    return (0, jsx.jsx)("button", {
      type: "button",
      className: "src-link report-open",
      "aria-expanded": false,
      onClick: function () { setOpen(true); setError(""); },
      children: "Report a wrong answer",
    });
  }

  return (0, jsx.jsxs)("form", {
    className: "report-form",
    onSubmit: function (event) { event.preventDefault(); send(); },
    children: [
      (0, jsx.jsx)("label", {
        className: "report-label",
        htmlFor: "report-what",
        children: "What looks wrong with this question?",
      }),
      (0, jsx.jsx)("textarea", {
        id: "report-what",
        className: "input report-text",
        rows: 3,
        maxLength: 1200,
        value: text,
        placeholder: "The answer says B, but the slide says C.",
        onChange: function (event) { setText(event.target.value); setError(""); },
      }),
      (0, jsx.jsx)("p", {
        className: "note report-note",
        children: "Goes to the site's owner only, together with this question and the lecture. Nothing about you is sent, just what you type here.",
      }),
      error
        ? (0, jsx.jsx)("p", { className: "report-error", role: "alert", children: error })
        : null,
      (0, jsx.jsxs)("div", {
        className: "row-btns report-actions",
        children: [
          (0, jsx.jsx)("button", {
            type: "submit",
            className: "src-link report-send",
            disabled: state === "sending",
            children: state === "sending" ? "Sending\u2026" : "Send the report",
          }),
          (0, jsx.jsx)("button", {
            type: "button",
            className: "linkbtn",
            onClick: function () { setOpen(false); setError(""); },
            children: "Cancel",
          }),
        ],
      }),
    ],
  });
}

/**
 * A link on the account page, for the owner only. It asks the database who this
 * account is; a student never sees it, and would get nothing if they typed the
 * address themselves.
 */
export function OwnerLink(props) {
  var go = props.go;
  var auth = props.auth;
  var [owner, setOwner] = React.default.useState(false);
  var epoch = auth && auth.epoch;

  React.default.useEffect(function () {
    var alive = true;
    (async function () {
      try {
        if (!auth) return;
        var token = await auth.getToken();
        if (!token) return;
        var answer = await amIOwner(token);
        if (alive) setOwner(answer === true);
      } catch (error) {
        if (alive) setOwner(false);
      }
    })();
    return function () { alive = false; };
  }, [epoch]);

  if (!owner) return null;
  return (0, jsx.jsxs)("div", {
    className: "row-btns owner-link",
    children: [
      (0, jsx.jsx)(Button, { variant: "secondary", onClick: function () { go("/reports"); }, children: "Reports from students" }),
    ],
  });
}

function when(iso) {
  var at = Date.parse(iso);
  if (Number.isNaN(at)) return "";
  var minutes = Math.round((Date.now() - at) / 60000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return minutes + (minutes === 1 ? " minute ago" : " minutes ago");
  var hours = Math.round(minutes / 60);
  if (hours < 24) return hours + (hours === 1 ? " hour ago" : " hours ago");
  var days = Math.round(hours / 24);
  if (days < 8) return days + (days === 1 ? " day ago" : " days ago");
  return new Date(at).toLocaleDateString();
}

/** The owner's page. Useless to anyone else: the database answers only for the allowlisted email. */
export function ReportsPage(props) {
  var go = props.go;
  var auth = props.auth || null;
  var [phase, setPhase] = React.default.useState("loading");
  var [rows, setRows] = React.default.useState([]);
  var [error, setError] = React.default.useState("");
  var [busy, setBusy] = React.default.useState("");
  var [reload, setReload] = React.default.useState(0);
  var epoch = auth && auth.epoch;
  var userId = auth && auth.user && auth.user.id;

  React.default.useEffect(function () {
    var alive = true;
    (async function () {
      if (!auth || !auth.user) {
        if (alive) setPhase("guest");
        return;
      }
      setPhase("loading");
      setError("");
      try {
        var token = await auth.getToken();
        if (!token) {
          if (alive) setPhase("guest");
          return;
        }
        var owner = await amIOwner(token);
        if (!alive) return;
        if (!owner) {
          setPhase("stranger");
          return;
        }
        var data = await listReports(token);
        if (!alive) return;
        setRows(Array.isArray(data) ? data : []);
        setPhase("owner");
      } catch (failure) {
        if (!alive) return;
        setError(failure && failure.message ? failure.message : "The reports could not be read just now.");
        setPhase("error");
      }
    })();
    return function () { alive = false; };
  }, [epoch, userId, reload]);

  var toggle = async function (row) {
    if (busy) return;
    setBusy(row.id);
    setError("");
    try {
      var token = await auth.getToken();
      var next = row.status === "done" ? "new" : "done";
      await markReport(token, row.id, next === "done");
      setRows(function (current) {
        return current.map(function (item) {
          return item.id === row.id ? Object.assign({}, item, { status: next }) : item;
        });
      });
    } catch (failure) {
      setError(failure && failure.message ? failure.message : "That could not be saved just now.");
    } finally {
      setBusy("");
    }
  };

  var open = rows.filter(function (row) { return row.status !== "done"; }).length;
  var done = rows.length - open;

  var body;
  if (phase === "loading") {
    body = (0, jsx.jsx)("p", { className: "note", children: "Reading the reports\u2026" });
  } else if (phase === "guest") {
    body = (0, jsx.jsxs)(Group, {
      label: "Sign in first",
      children: [
        (0, jsx.jsx)("p", { className: "note", children: "This page is the site owner's, so it needs the owner's account. Students do not need one to report a wrong answer." }),
        (0, jsx.jsxs)("div", {
          className: "row-btns",
          children: [(0, jsx.jsx)(Button, { variant: "primary", onClick: function () { go("/account"); }, children: "Go to the account page" })],
        }),
      ],
    });
  } else if (phase === "stranger") {
    body = (0, jsx.jsxs)(Group, {
      label: "Not your page",
      children: [
        (0, jsx.jsx)("p", { className: "note", children: "This account is not the site owner's, so there is nothing here to read." }),
        (0, jsx.jsxs)("div", {
          className: "row-btns",
          children: [(0, jsx.jsx)(Button, { variant: "secondary", onClick: function () { go("/"); }, children: "Back to the site" })],
        }),
      ],
    });
  } else if (phase === "error") {
    body = (0, jsx.jsxs)(Group, {
      label: "That did not work",
      children: [
        (0, jsx.jsx)("p", { className: "report-error", role: "alert", children: error }),
        (0, jsx.jsxs)("div", {
          className: "row-btns",
          children: [(0, jsx.jsx)(Button, { variant: "secondary", onClick: function () { setReload(reload + 1); }, children: "Try again" })],
        }),
      ],
    });
  } else if (rows.length === 0) {
    body = (0, jsx.jsx)(Group, {
      label: "Nothing yet",
      children: (0, jsx.jsx)("p", { className: "note", children: "No one has reported a wrong answer yet." }),
    });
  } else {
    body = (0, jsx.jsxs)(Group, {
      label: "Newest first",
      children: [
        (0, jsx.jsx)("p", { className: "note report-count", children: open + " still to fix \u00B7 " + done + " dealt with" }),
        error ? (0, jsx.jsx)("p", { className: "report-error", role: "alert", children: error }) : null,
        rows.map(function (row) {
          var title = row.lecture_title || "";
          var num = row.lecture_num || "";
          var where = (num ? "Lecture " + num : "Lecture") + (title ? " \u00B7 " + title : "");
          var target = "/l/" + row.lecture_id + "?tab=questions" + (row.question_no ? "&q=" + row.question_no : "");
          return (0, jsx.jsxs)("article", {
            className: "report-row" + (row.status === "done" ? " is-done" : ""),
            "data-report-id": row.id,
            children: [
              (0, jsx.jsxs)("p", {
                className: "report-where",
                children: [
                  (0, jsx.jsx)("b", { children: where }),
                  row.question_no ? " \u00B7 question " + row.question_no : "",
                  row.subject ? (0, jsx.jsx)("span", { className: "report-subject", children: " \u00B7 " + row.subject }) : null,
                ],
              }),
              row.question_text
                ? (0, jsx.jsx)("p", { className: "report-question", dir: "auto", children: row.question_text })
                : null,
              (0, jsx.jsx)("p", { className: "report-what", dir: "auto", children: row.message }),
              (0, jsx.jsxs)("p", {
                className: "report-meta",
                children: [
                  when(row.created_at),
                  " \u00B7 ",
                  row.status === "done" ? "dealt with" : "new",
                ],
              }),
              (0, jsx.jsxs)("div", {
                className: "row-btns report-actions",
                children: [
                  (0, jsx.jsx)(Button, { variant: "secondary", onClick: function () { go(target); }, children: "Open the question" }),
                  (0, jsx.jsx)(Button, {
                    variant: "secondary",
                    onClick: function () { toggle(row); },
                    children: busy === row.id ? "Saving\u2026" : row.status === "done" ? "Mark as not dealt with" : "Mark as dealt with",
                  }),
                ],
              }),
            ],
          }, row.id);
        }),
      ],
    });
  }

  return (0, jsx.jsxs)(Page, {
    children: [
      (0, jsx.jsx)(Nav, {}),
      (0, jsx.jsx)(Header, {
        title: "Reports",
        fact: "Owner only",
        factKnown: true,
        intro: "What students sent from a question that looked wrong. Newest first. Nothing here says who sent it, because nothing about them is stored.",
      }),
      body,
    ],
  });
}
