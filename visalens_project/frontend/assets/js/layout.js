/* VisaLens shared app shell.
   Every authenticated page mounts the same sidebar via VisaLensLayout.mount(key),
   so navigating between pages no longer changes branding, nav items, or layout.
   Requires assets/js/app.js to be loaded first (for VisaLensAPI). */
(function () {
  var NAV_ITEMS = [
    { key: "home", label: "Home", href: "home.html", icon: "home" },
    { key: "new", label: "New Assessment", href: "form.html", icon: "note_add" },
    { key: "analysis", label: "Analysis Report", href: "analysis_result.html", icon: "shield" },
    { key: "delay", label: "Delay Estimates", href: "delay_estimates.html", icon: "schedule" },
    { key: "documents", label: "Documents", href: "documents.html", icon: "description" },
    { key: "saved", label: "Saved Applications", href: "saved_applications.html", icon: "folder_open" },
    { key: "explorer", label: "Destination Explorer", href: "explorer.html", icon: "explore" },
  ];

  function escapeHtml(str) {
    return String(str || "").replace(/[&<>"']/g, function (c) {
      return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c];
    });
  }

  function initials(name) {
    var parts = String(name || "").trim().split(/\s+/).filter(Boolean);
    if (!parts.length) return "VL";
    var first = parts[0][0] || "";
    var second = parts.length > 1 ? (parts[parts.length - 1][0] || "") : "";
    return (first + second).toUpperCase();
  }

  function navLinkHtml(item, activeKey) {
    var active = item.key === activeKey;
    var activeClasses = active
      ? "bg-secondary-container text-on-secondary-container font-bold"
      : "text-on-surface-variant hover:bg-surface-container-high hover:text-on-surface";
    return (
      '<a href="' + item.href + '" class="flex items-center gap-md px-md py-sm rounded font-body-sm text-body-sm transition-colors ' + activeClasses + '">' +
        '<span class="material-symbols-outlined text-[20px]">' + item.icon + "</span>" +
        "<span>" + item.label + "</span>" +
      "</a>"
    );
  }

  function sidebarHtml(activeKey, user) {
    var navHtml = NAV_ITEMS.map(function (item) { return navLinkHtml(item, activeKey); }).join("");
    var name = escapeHtml(user.name || "Guest User");
    var email = escapeHtml(user.email || "");

    return (
      // Desktop fixed sidebar
      '<aside class="hidden md:flex flex-col fixed left-0 top-0 h-screen w-64 bg-surface-container-low border-r border-outline-variant z-40 py-lg px-md">' +
        '<div class="flex items-center gap-sm px-sm mb-lg cursor-pointer" onclick="window.location.href=\'home.html\'">' +
          '<div class="w-9 h-9 rounded bg-primary text-on-primary flex items-center justify-center font-bold text-body-sm">VL</div>' +
          '<div class="leading-tight">' +
            '<p class="font-headline-md text-body-lg font-bold text-on-surface">VisaLens</p>' +
            '<p class="text-[11px] text-on-surface-variant">Visa Risk Intelligence</p>' +
          "</div>" +
        "</div>" +
        '<nav class="flex-1 flex flex-col gap-xs overflow-y-auto">' + navHtml + "</nav>" +
        '<div class="pt-md mt-md border-t border-outline-variant">' +
          '<div class="flex items-center gap-sm px-sm py-sm">' +
            '<div class="w-9 h-9 rounded-full bg-primary text-on-primary flex items-center justify-center font-bold text-body-sm shrink-0">' + initials(user.name) + "</div>" +
            '<div class="min-w-0 flex-1">' +
              '<p class="text-body-sm font-semibold text-on-surface truncate">' + name + "</p>" +
              '<p class="text-[11px] text-on-surface-variant truncate">' + email + "</p>" +
            "</div>" +
          "</div>" +
          '<button id="visalensLogoutBtn" class="w-full mt-xs flex items-center gap-sm px-sm py-sm rounded font-body-sm text-body-sm text-error hover:bg-error-container/40 transition-colors">' +
            '<span class="material-symbols-outlined text-[20px]">logout</span> Sign Out' +
          "</button>" +
        "</div>" +
      "</aside>" +
      // Mobile top bar + slide-down nav
      '<div class="md:hidden fixed top-0 left-0 w-full bg-surface-container-low border-b border-outline-variant z-40 flex items-center justify-between px-md py-sm">' +
        '<div class="flex items-center gap-sm cursor-pointer" onclick="window.location.href=\'home.html\'">' +
          '<div class="w-8 h-8 rounded bg-primary text-on-primary flex items-center justify-center font-bold text-[13px]">VL</div>' +
          '<span class="font-headline-md text-body-lg font-bold text-on-surface">VisaLens</span>' +
        "</div>" +
        '<button id="visalensMobileMenuBtn" class="material-symbols-outlined text-on-surface" aria-label="Menu">menu</button>' +
      "</div>" +
      '<div id="visalensMobileNav" class="md:hidden hidden fixed top-[57px] left-0 w-full bg-surface-container-lowest border-b border-outline-variant z-30 p-md flex flex-col gap-xs max-h-[75vh] overflow-y-auto">' +
        navHtml +
        '<button id="visalensMobileLogoutBtn" class="w-full mt-xs flex items-center gap-sm px-md py-sm rounded font-body-sm text-body-sm text-error hover:bg-error-container/40 transition-colors">' +
          '<span class="material-symbols-outlined text-[20px]">logout</span> Sign Out' +
        "</button>" +
      "</div>"
    );
  }

  function signOut() {
    if (window.VisaLensAPI) VisaLensAPI.clearSession();
    window.location.href = "index.html";
  }

  function mount(activeKey) {
    var mountPoint = document.getElementById("visalensSidebar");
    if (!mountPoint) return;
    var user = (window.VisaLensAPI && VisaLensAPI.getUser()) || {};
    mountPoint.innerHTML = sidebarHtml(activeKey, user);

    var menuBtn = document.getElementById("visalensMobileMenuBtn");
    var mobileNav = document.getElementById("visalensMobileNav");
    if (menuBtn && mobileNav) {
      menuBtn.addEventListener("click", function () {
        mobileNav.classList.toggle("hidden");
      });
    }
    var logoutBtn = document.getElementById("visalensLogoutBtn");
    if (logoutBtn) logoutBtn.addEventListener("click", signOut);
    var mobileLogoutBtn = document.getElementById("visalensMobileLogoutBtn");
    if (mobileLogoutBtn) mobileLogoutBtn.addEventListener("click", signOut);
  }

  window.VisaLensLayout = { mount: mount, NAV_ITEMS: NAV_ITEMS };
})();
