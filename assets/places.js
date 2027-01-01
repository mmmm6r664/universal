/* Universal Relocations — Google Places autocomplete + clean-country capture.
   Ported from the WordPress snippets (ur-country-capture.js / ur-origin-dropdown.js):
   attaches Google Places Autocomplete to any input[data-places], and on selection
   writes the clean origin/destination COUNTRY (USA / UAE / India / …) into the
   hidden field named by data-country-field, so leads route correctly in Salesforce.
   Falls back to parsing typed text when Google isn't available or no suggestion is picked. */
(function () {
  "use strict";
  var NAMES = { US: "USA", AE: "UAE" };
  var STATES = " AL AK AZ AR CA CO CT DE FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY DC ";
  var PROV = " ON BC AB QC MB SK NS NB NL PE ";

  // Derive a clean country from free text when no Google suggestion is chosen.
  function fromText(t) {
    t = (t || "").trim();
    var p = t.split(/,| - /);
    if (p.length < 2) return t;
    var last = p[p.length - 1].trim(), code = last.toUpperCase();
    if (code.length === 2 && STATES.indexOf(" " + code + " ") > -1) return "USA";
    if (code.length === 2 && PROV.indexOf(" " + code + " ") > -1) return "Canada";
    if (/^united arab emirates$/i.test(last)) return "UAE";
    if (/^united states( of america)?$/i.test(last)) return "USA";
    return last;
  }

  function setCountry(inp, val, how) {
    if (!inp) return;
    inp.setAttribute("data-country", val || "");
    var form = inp.form, key = inp.getAttribute("data-country-field");
    if (form && key) {
      var h = form.querySelector('input[name="' + key + '"]');
      if (h) { h.value = val || ""; h.setAttribute("data-how", how); }
    }
  }

  window.__urPlacesActive = false;

  // Google Maps JS API callback (named in the script URL).
  window.initURPlaces = function () {
    var pl = window.google && window.google.maps && window.google.maps.places;
    if (!pl || !pl.Autocomplete) return;
    window.__urPlacesActive = true;
    document.querySelectorAll("input[data-places]").forEach(function (inp) {
      if (inp.__urPlaces) return; inp.__urPlaces = 1;
      var ac;
      try {
        ac = new pl.Autocomplete(inp, {
          fields: ["address_components", "formatted_address", "name"],
          types: ["geocode"]
        });
      } catch (e) { return; }
      ac.addListener("place_changed", function () {
        var place = ac.getPlace() || {};
        var c = (place.address_components || []).filter(function (x) {
          return x.types.indexOf("country") > -1;
        })[0];
        if (place.formatted_address) inp.value = place.formatted_address;
        setTimeout(function () {
          if (c) setCountry(inp, NAMES[c.short_name] || c.long_name, "google");
          else setCountry(inp, fromText(inp.value), "text");
        }, 0);
      });
    });
    // Don't let Enter submit the form while the Google dropdown is open.
    document.addEventListener("keydown", function (e) {
      if (e.key === "Enter" && e.target && e.target.hasAttribute && e.target.hasAttribute("data-places")) {
        var pac = document.querySelector(".pac-container");
        if (pac && pac.offsetParent !== null) e.preventDefault();
      }
    }, true);
  };

  // Auto-activate when the Google Maps Places library becomes available from ANY source
  // (our own loader, or the GTM container) — so autocomplete works without a separate callback.
  (function poll(n) {
    if (window.google && window.google.maps && window.google.maps.places) { window.initURPlaces(); return; }
    if (n > 120) return;                 // give up after ~60s
    setTimeout(function () { poll(n + 1); }, 500);
  })(0);

  // Text fallback so the country is still captured without Google.
  document.addEventListener("input", function (e) {
    var el = e.target;
    if (el && el.hasAttribute && el.hasAttribute("data-places")) {
      setCountry(el, fromText(el.value), "typed");
      el.setCustomValidity && el.setCustomValidity("");  // clear any prior "pick from list" error
    }
  }, true);

  // Require a Google-picked location — but ONLY when Google autocomplete is active
  // (safety net: if Google isn't loaded, typed text is accepted, as on the WP site).
  document.addEventListener("submit", function (e) {
    var form = e.target;
    if (!window.__urPlacesActive || !form.querySelectorAll) return;
    var bad = null;
    form.querySelectorAll("input[data-places]").forEach(function (inp) {
      if (inp.value.trim() && inp.getAttribute("data-how") !== "google") {
        inp.setCustomValidity("Please select your location from the list.");
        if (!bad) bad = inp;
      } else {
        inp.setCustomValidity("");
      }
    });
    if (bad) { e.preventDefault(); if (form.reportValidity) form.reportValidity(); }
  }, true);
})();
