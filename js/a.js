// Mixpanel for booksville.app. Same project as the app; every web event starts with "Web "
// and carries Platform = "Website" (app events never do), so the two never mix.
// City, region and country come from the IP on Mixpanel's side, like the app. No cookies.
(function (f, b) { if (!b.__SV) { var e, g, i, h; window.mixpanel = b; b._i = []; b.init = function (e, f, c) { function g(a, d) { var b = d.split("."); 2 == b.length && ((a = a[b[0]]), (d = b[1])); a[d] = function () { a.push([d].concat(Array.prototype.slice.call(arguments, 0))); }; } var a = b; "undefined" !== typeof c ? (a = b[c] = []) : (c = "mixpanel"); a.people = a.people || []; a.toString = function (a) { var d = "mixpanel"; "mixpanel" !== c && (d += "." + c); a || (d += " (stub)"); return d; }; a.people.toString = function () { return a.toString(1) + ".people (stub)"; }; i = "disable time_event track track_pageview track_links track_forms track_with_groups add_group set_group remove_group register register_once alias unregister identify name_tag set_config reset opt_in_tracking opt_out_tracking has_opted_in_tracking has_opted_out_tracking clear_opt_in_out_tracking start_batch_senders people.set people.set_once people.unset people.increment people.append people.union people.track_charge people.clear_charges people.delete_user people.remove".split(" "); for (h = 0; h < i.length; h++) g(a, i[h]); b._i.push([e, f, c]); }; b.__SV = 1.2; e = f.createElement("script"); e.type = "text/javascript"; e.async = !0; e.src = "https://cdn.mxpnl.com/libs/mixpanel-2-latest.min.js"; g = f.getElementsByTagName("script")[0]; g.parentNode.insertBefore(e, g); } })(document, window.mixpanel || []);

mixpanel.init("b265f5d820b5fce010be7104e75b044f", {
  persistence: "localStorage",
  track_pageview: false,          // we send our own "Web Page Viewed"
  autocapture: false,             // only the named events below
  record_sessions_percent: 100,   // session replay, like the app; typed text is masked
  record_mask_text_selector: "input, textarea, select"
});

(function () {
  var path = location.pathname;
  var ref = document.referrer ? new URL(document.referrer).hostname : "";
  function source() {
    var q = new URLSearchParams(location.search), u = q.get("utm_source");
    if (u) return u;
    if (!ref || ref === location.hostname) return "Direct";
    var known = [["google", "Google"], ["bing", "Bing"], ["duckduckgo", "DuckDuckGo"], ["yahoo", "Yahoo"], ["pinterest", "Pinterest"],
      ["reddit", "Reddit"], ["instagram", "Instagram"], ["tiktok", "TikTok"], ["facebook", "Facebook"], ["t.co", "X"], ["twitter", "X"],
      ["alternativeto", "AlternativeTo"], ["chatgpt", "ChatGPT"], ["openai", "ChatGPT"], ["perplexity", "Perplexity"], ["apple.com", "App Store"]];
    for (var i = 0; i < known.length; i++) if (ref.indexOf(known[i][0]) !== -1) return known[i][1];
    return ref;
  }
  function type() {
    if (path === "/" || path === "/index.html") return "Home";
    if (/^\/u\//.test(path)) return "Friend Invite";
    if (/^\/e\//.test(path)) return "Event Link";
    if (path === "/blog/") return "Blog Index";
    if (/^\/blog\//.test(path)) return "Blog Post";
    if (path === "/tools/") return "Tools Index";
    if (/^\/tools\//.test(path)) return "Tool";
    if (/^\/about/.test(path)) return "About";
    if (/privacy|terms/.test(path)) return "Legal";
    return "Not Found";
  }
  var slug = (path.match(/^\/(?:blog|tools|e)\/([^\/]+)/) || [])[1] || "";
  mixpanel.unregister("platform");   // tag from the first version (Dec 12); "Platform" replaces it
  mixpanel.register({ "App": "BooksVille", "Platform": "Website", "Page": path, "Page Type": type() });
  mixpanel.register_once({ "First Source": source(), "First Page": path });

  var page = { "Title": document.title.replace(/ \| BooksVille$/, ""), "Source": source(), "Slug": slug };
  var invite = path.match(/^\/u\/([A-Za-z0-9_.]{1,20})\/?$/);
  if (invite) page["Inviter"] = invite[1].toLowerCase();
  mixpanel.track("Web Page Viewed", page);

  // Taps: App Store (the conversion), downloads, and every other link.
  document.addEventListener("click", function (e) {
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a) return;
    var href = a.href, text = (a.textContent || a.getAttribute("aria-label") || "").trim().slice(0, 80);
    var where = a.closest("nav") ? "Nav" : a.closest("footer") ? "Footer" : a.closest(".cta, .join") ? "Button" : "In Text";
    var beacon = { transport: "sendBeacon" };
    if (/apps\.apple\.com|testflight\.apple\.com/.test(href)) {
      mixpanel.track("Web App Store Tapped", { "Button Text": text, "Placement": where }, beacon);
    } else if (a.hasAttribute("download") || /\.pdf($|\?)/.test(href)) {
      mixpanel.track("Web File Downloaded", { "File": href.split("/").pop() }, beacon);
    } else {
      var internal = a.hostname === location.hostname;
      mixpanel.track("Web Link Clicked", { "Link Text": text, "Link URL": internal ? a.pathname : href, "Internal": internal, "Placement": where }, beacon);
    }
  });

  // How far they read: 25 / 50 / 75 / 100 percent, once each.
  var marks = [25, 50, 75, 100], hit = {};
  function onScroll() {
    var h = document.documentElement, max = h.scrollHeight - h.clientHeight;
    var pct = max <= 0 ? 100 : Math.round((h.scrollTop || document.body.scrollTop) / max * 100);
    for (var i = 0; i < marks.length; i++) if (pct >= marks[i] && !hit[marks[i]]) {
      hit[marks[i]] = 1; mixpanel.track("Web Page Scrolled", { "Depth": marks[i] });
    }
  }
  addEventListener("scroll", onScroll, { passive: true });

  // Free tools: the first time someone changes an input on a tool page.
  var used = false;
  document.addEventListener("input", function (e) {
    if (used || !e.target.closest || !e.target.closest(".tool, .calc")) return;
    used = true; mixpanel.track("Web Tool Used", { "Tool": slug });
  });

  // Time on page, sent once when they leave or switch away.
  var start = Date.now(), left = false;
  function leave() {
    if (left) return; left = true;
    var deepest = 0; for (var k in hit) deepest = Math.max(deepest, +k);
    mixpanel.track("Web Page Left", { "Seconds": Math.round((Date.now() - start) / 1000), "Max Depth": deepest }, { transport: "sendBeacon" });
  }
  addEventListener("pagehide", leave);
  document.addEventListener("visibilitychange", function () { if (document.visibilityState === "hidden") leave(); });
})();
