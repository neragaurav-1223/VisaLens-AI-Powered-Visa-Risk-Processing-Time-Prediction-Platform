/* VisaLens shared frontend helper.
   Loaded on every page. Provides:
   - VisaLensAPI: talks to the Flask backend
   - VisaLensForm: accumulates the 5-step application form in localStorage
   Backend is served from the same origin (Flask serves this frontend too),
   so API_BASE is left empty.
*/
(function () {
  const API_BASE = "";
  const TOKEN_KEY = "visalens_token";
  const USER_KEY = "visalens_user";
  const FORM_DRAFT_KEY = "visalens_form_draft";
  const CURRENT_APP_KEY = "visalens_current_application_id";

  function getToken() {
    return localStorage.getItem(TOKEN_KEY);
  }

  function setSession(token, user) {
    localStorage.setItem(TOKEN_KEY, token);
    localStorage.setItem(USER_KEY, JSON.stringify(user || {}));
    try { sessionStorage.setItem("loggedIn", "true"); } catch (e) {}
  }

  function clearSession() {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
    try {
      sessionStorage.removeItem("loggedIn");
      document.cookie = "loggedIn=; path=/; max-age=0";
    } catch (e) {}
  }

  function getUser() {
    try { return JSON.parse(localStorage.getItem(USER_KEY) || "{}"); }
    catch (e) { return {}; }
  }

  function isLoggedIn() {
    return !!getToken();
  }

  async function request(path, options) {
    options = options || {};
    const headers = Object.assign({ "Content-Type": "application/json" }, options.headers || {});
    const token = getToken();
    if (token) headers["Authorization"] = "Bearer " + token;

    const resp = await fetch(API_BASE + path, Object.assign({}, options, { headers }));
    let body = null;
    try { body = await resp.json(); } catch (e) { /* no json body */ }

    if (!resp.ok) {
      // A 401 on a request that carried a token means the session itself is
      // dead (expired, or signed with a JWT_SECRET the server no longer
      // uses) rather than "this particular action failed". Don't leave the
      // page stuck showing a raw backend error in that case - clear the
      // stale session and send the person back to log in.
      const currentPage = window.location.pathname.split("/").pop() || "home.html";
      if (token && resp.status === 401 && currentPage !== "login.html") {
        clearSession();
        window.location.href = "login.html?redirect=" + encodeURIComponent(currentPage) + "&reason=session_expired";
      }
      const message = (body && body.error) ? body.error : ("Request failed (" + resp.status + ")");
      const err = new Error(message);
      err.status = resp.status;
      err.body = body;
      throw err;
    }
    return body;
  }

  const VisaLensAPI = {
    isLoggedIn,
    getUser,
    clearSession,

    register(name, email, password) {
      return request("/api/auth/register", {
        method: "POST",
        body: JSON.stringify({ name, email, password }),
      }).then((data) => { setSession(data.token, data.user); return data; });
    },

    login(email, password) {
      return request("/api/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      }).then((data) => { setSession(data.token, data.user); return data; });
    },

    me() {
      return request("/api/auth/me");
    },

    createApplication(data, analyze) {
      return request("/api/applications", {
        method: "POST",
        body: JSON.stringify({ data: data, analyze: analyze !== false }),
      });
    },

    updateApplication(id, data, analyze) {
      return request("/api/applications/" + id, {
        method: "PUT",
        body: JSON.stringify({ data: data, analyze: !!analyze }),
      });
    },

    listApplications() {
      return request("/api/applications");
    },

    getApplication(id) {
      return request("/api/applications/" + id);
    },

    deleteApplication(id) {
      return request("/api/applications/" + id, { method: "DELETE" });
    },

    updateDocuments(id, checklist) {
      return request("/api/applications/" + id + "/documents", {
        method: "PUT",
        body: JSON.stringify({ documents_checklist: checklist }),
      });
    },

    explorer(params) {
      const qs = new URLSearchParams(params || {}).toString();
      return request("/api/explorer" + (qs ? "?" + qs : ""));
    },
  };

  // ---- Multi-step form draft accumulation (localStorage) ----
  const VisaLensForm = {
    saveSection(fields) {
      const draft = VisaLensForm.getDraft();
      Object.assign(draft, fields);
      localStorage.setItem(FORM_DRAFT_KEY, JSON.stringify(draft));
      return draft;
    },
    getDraft() {
      try { return JSON.parse(localStorage.getItem(FORM_DRAFT_KEY) || "{}"); }
      catch (e) { return {}; }
    },
    clearDraft() {
      localStorage.removeItem(FORM_DRAFT_KEY);
    },
    setCurrentApplicationId(id) {
      localStorage.setItem(CURRENT_APP_KEY, String(id));
    },
    getCurrentApplicationId() {
      return localStorage.getItem(CURRENT_APP_KEY);
    },
    // Collects value of every element whose id is in `ids` on the current page
    collectFromIds(ids) {
      const out = {};
      ids.forEach((id) => {
        const el = document.getElementById(id);
        if (!el) return;
        if (el.type === "checkbox") out[id] = el.checked;
        else out[id] = el.value;
      });
      return out;
    },
    // Prefills form fields on the current page from the saved draft
    prefillFromDraft() {
      const draft = VisaLensForm.getDraft();
      Object.keys(draft).forEach((id) => {
        const el = document.getElementById(id);
        if (!el) return;
        if (el.type === "checkbox") el.checked = !!draft[id];
        else el.value = draft[id];
      });
    },
  };

  window.VisaLensAPI = VisaLensAPI;
  window.VisaLensForm = VisaLensForm;

  // Small helper other pages can call to render an inline error banner
  window.visaLensShowError = function (message) {
    console.error(message);
    alert(message);
  };
})();
