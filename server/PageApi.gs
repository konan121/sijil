/**
 * السجل التفاعلي — 1.3 تجريبي (2026-11-13)
 * JSON API for the static site (https://konan121.github.io/sijil/).
 *
 * Add this file to the Apps Script project "السجل التفاعلي — الخادم" next to Code.gs,
 * then make this the FIRST line inside the existing doPost(e) in Code.gs:
 *
 *     var pj = pageApi_(e); if (pj) return pj;
 *
 * Nothing else changes:
 *  - doGet (the current pages, ?v=beta included) is untouched.
 *  - The sync API (?api=export|import|putAsset|migrate|promote|rollback, SYNC_KEY) is untouched:
 *    pageApi_ only claims bodies that carry "action" and no "api"; anything else returns null
 *    and doPost continues exactly as before.
 *  - Each action calls the SAME server function google.script.run calls today, with the same
 *    arguments, so token checks, teacher/coordinator permissions and logging are the existing ones.
 *
 * Request  (POST, Content-Type: text/plain — no CORS preflight):
 *   {"action":"login","pin":"1234"}
 *   {"action":"<name>","token":"<session token>","args":[...the rest of the arguments...]}
 * Response:
 *   {"ok":true,"result":<what the function returned>}
 *   {"ok":false,"error":"<message>","code":"DENIED"|"AUTH"|"ERROR"}
 *
 * No secrets here: SYNC_KEY, GEMINI_KEY and the PINs stay in Script Properties.
 */

function pageApiFns_() {
  // The exact functions the page calls through google.script.run today.
  return {
    login: login,
    load: load,
    changes: changes,
    saveCells: saveCells,
    setClass: setClass,
    setConfig: setConfig,
    getAsset: getAsset,
    setWorkbook: setWorkbook,
    readSheetPhoto: readSheetPhoto
  };
}

function pageApi_(e) {
  if (!e || !e.postData || !e.postData.contents) return null;
  if (e.parameter && (e.parameter.api || e.parameter.key)) return null;   // sync calls (?key=…&api=…) stay on api_
  var b;
  try { b = JSON.parse(e.postData.contents); } catch (err) { return null; }
  if (!b || typeof b !== 'object' || b.api || b.key || typeof b.action !== 'string') return null;

  var out;
  try {
    var fns = pageApiFns_();
    if (!Object.prototype.hasOwnProperty.call(fns, b.action)) throw new Error('DENIED unknown action');
    var result;
    if (b.action === 'login') {
      result = fns.login(b.pin);
    } else {
      var args = Array.isArray(b.args) ? b.args : [];
      result = fns[b.action].apply(null, [b.token].concat(args));
    }
    out = { ok: true, result: result === undefined ? null : result };
  } catch (err) {
    var msg = String((err && err.message) || err || '');
    var code = msg.indexOf('DENIED') >= 0 ? 'DENIED' : msg.indexOf('AUTH') >= 0 ? 'AUTH' : 'ERROR';
    if (code === 'ERROR') console.warn('pageApi ' + b.action + ': ' + msg);
    out = { ok: false, error: msg, code: code };
  }
  return ContentService.createTextOutput(JSON.stringify(out)).setMimeType(ContentService.MimeType.JSON);
}
