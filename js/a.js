// Mixpanel for booksville.app: same project as the app, events tagged platform=web.
// No cookies (localStorage only). Tracks page views and taps on App Store links.
(function (f, b) { if (!b.__SV) { var e, g, i, h; window.mixpanel = b; b._i = []; b.init = function (e, f, c) { function g(a, d) { var b = d.split("."); 2 == b.length && ((a = a[b[0]]), (d = b[1])); a[d] = function () { a.push([d].concat(Array.prototype.slice.call(arguments, 0))); }; } var a = b; "undefined" !== typeof c ? (a = b[c] = []) : (c = "mixpanel"); a.people = a.people || []; a.toString = function (a) { var d = "mixpanel"; "mixpanel" !== c && (d += "." + c); a || (d += " (stub)"); return d; }; a.people.toString = function () { return a.toString(1) + ".people (stub)"; }; i = "disable time_event track track_pageview track_links track_forms track_with_groups add_group set_group remove_group register register_once alias unregister identify name_tag set_config reset opt_in_tracking opt_out_tracking has_opted_in_tracking has_opted_out_tracking clear_opt_in_out_tracking start_batch_senders people.set people.set_once people.unset people.increment people.append people.union people.track_charge people.clear_charges people.delete_user people.remove".split(" "); for (h = 0; h < i.length; h++) g(a, i[h]); b._i.push([e, f, c]); }; b.__SV = 1.2; e = f.createElement("script"); e.type = "text/javascript"; e.async = !0; e.src = "https://cdn.mxpnl.com/libs/mixpanel-2-latest.min.js"; g = f.getElementsByTagName("script")[0]; g.parentNode.insertBefore(e, g); } })(document, window.mixpanel || []);

mixpanel.init("b265f5d820b5fce010be7104e75b044f", { persistence: "localStorage", track_pageview: "url-with-path", autocapture: false });
mixpanel.register({ platform: "web" });

// App Store taps: the one conversion the site exists for.
document.addEventListener("click", function (e) {
  var a = e.target.closest && e.target.closest('a[href*="apps.apple.com"]');
  if (!a) return;
  mixpanel.track("Web App Store Tap", { page: location.pathname, link_text: (a.textContent || "").trim().slice(0, 60) }, { transport: "sendBeacon" });
});
