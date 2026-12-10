// app.js — PowerPlan front-end helpers (vanilla JS, no libraries except Chart.js on chart pages).

window.PowerPlan = (function () {
  "use strict";

  var COLORS = {
    text: "#1E1B3A",
    soft: "#8C89A6",
    grid: "rgba(30, 27, 58, 0.07)",
    violet: "#6A4CFF",
    purple: "#8B6CFF",
    pink: "#FF2E93",
    orange: "#FF8A3D",
    yellow: "#FFC83B",
    teal: "#21CFB4",
    slate: "#5F6A80"
  };

  // ---------- Schedule ring: click / Enter toggles a cut ----------
  function initClock(toggleUrl) {
    var segments = document.querySelectorAll(".clock .seg");
    segments.forEach(function (seg) {
      function toggle() {
        seg.style.opacity = "0.4";
        fetch(toggleUrl, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ hour: parseInt(seg.dataset.hour, 10) })
        })
          .then(function (r) { return r.json(); })
          .then(function (data) {
            if (data.ok) { window.location.reload(); }
            else { alert(data.error || "Could not change that hour."); seg.style.opacity = ""; }
          })
          .catch(function () { alert("The server did not answer. Is PowerPlan still running?"); seg.style.opacity = ""; });
      }
      seg.addEventListener("click", toggle);
      seg.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); toggle(); }
      });
    });
  }

  // ---------- Chart.js helpers ----------
  function chartDefaults() {
    if (!window.Chart) { return false; }
    Chart.defaults.font.family = '"Poppins", "Segoe UI", system-ui, sans-serif';
    Chart.defaults.font.size = 11;
    Chart.defaults.color = COLORS.soft;
    Chart.defaults.plugins.legend.labels.usePointStyle = true;
    Chart.defaults.plugins.legend.labels.boxWidth = 8;
    Chart.defaults.plugins.tooltip.backgroundColor = "#22203F";
    Chart.defaults.plugins.tooltip.padding = 10;
    Chart.defaults.plugins.tooltip.cornerRadius = 10;
    if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      Chart.defaults.animation = false;
    }
    return true;
  }

  function verticalGradient(ctx, area, top, bottom) {
    var g = ctx.createLinearGradient(0, area.top, 0, area.bottom);
    g.addColorStop(0, top);
    g.addColorStop(1, bottom);
    return g;
  }

  // Shade the cut hours behind a chart.
  var cutShadePlugin = {
    id: "cutShade",
    beforeDatasetsDraw: function (chart, args, opts) {
      var hours = opts && opts.hours;
      if (!hours || !hours.length) { return; }
      var x = chart.scales.x, area = chart.chartArea, ctx = chart.ctx;
      var step = (x.getPixelForValue(1) - x.getPixelForValue(0));
      ctx.save();
      ctx.fillStyle = "rgba(139, 108, 255, 0.10)";
      hours.forEach(function (h) {
        var px = x.getPixelForValue(h);
        ctx.fillRect(px - step / 2, area.top, step, area.bottom - area.top);
      });
      ctx.restore();
    }
  };

  function batteryLine(canvasId, labels, datasets, cutHours) {
    if (!chartDefaults()) { return; }
    var canvas = document.getElementById(canvasId);
    if (!canvas) { return; }
    return new Chart(canvas, {
      type: "line",
      data: { labels: labels, datasets: datasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: "index", intersect: false },
        scales: {
          y: { min: 0, max: 100, ticks: { callback: function (v) { return v + "%"; }, stepSize: 25 }, grid: { color: COLORS.grid }, border: { display: false } },
          x: { grid: { display: false }, border: { display: false }, ticks: { maxRotation: 0, autoSkip: true, maxTicksLimit: 12 } }
        },
        plugins: {
          legend: { display: datasets.length > 1, position: "top", align: "end" },
          tooltip: { callbacks: { label: function (c) { return " " + c.dataset.label + ": " + c.parsed.y.toFixed(0) + "%"; } } },
          cutShade: { hours: cutHours || [] }
        }
      },
      plugins: [cutShadePlugin]
    });
  }

  function lineDataset(label, data, top, bottom, stroke, dashed) {
    return {
      label: label,
      data: data,
      borderColor: stroke,
      borderWidth: 3,
      borderDash: dashed ? [6, 6] : [],
      pointRadius: 0,
      pointHoverRadius: 5,
      tension: 0.35,
      fill: !dashed,
      backgroundColor: function (context) {
        var chart = context.chart;
        if (!chart.chartArea) { return top; }
        return verticalGradient(chart.ctx, chart.chartArea, top, bottom);
      }
    };
  }

  function barChart(canvasId, labels, datasets, opts) {
    if (!chartDefaults()) { return; }
    var canvas = document.getElementById(canvasId);
    if (!canvas) { return; }
    opts = opts || {};
    return new Chart(canvas, {
      type: "bar",
      data: { labels: labels, datasets: datasets },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        indexAxis: opts.horizontal ? "y" : "x",
        scales: {
          x: { grid: { display: !!opts.horizontal, color: COLORS.grid }, border: { display: false }, ticks: { maxRotation: 0 } },
          y: { grid: { display: !opts.horizontal, color: COLORS.grid }, border: { display: false }, beginAtZero: true }
        },
        plugins: { legend: { position: "top", align: "end" } }
      }
    });
  }

  function barDataset(label, data, colorA, colorB) {
    return {
      label: label,
      data: data,
      borderRadius: 10,
      borderSkipped: false,
      maxBarThickness: 22,
      backgroundColor: function (context) {
        var chart = context.chart;
        if (!chart.chartArea) { return colorA; }
        var area = chart.chartArea;
        var g = chart.ctx.createLinearGradient(area.left, 0, area.right, 0);
        g.addColorStop(0, colorA);
        g.addColorStop(1, colorB);
        return g;
      }
    };
  }

  // ---------- Under the Hood: pointer walking round the ring ----------
  function initRingWalker() {
    var nodes = document.querySelectorAll(".ring-node");
    var pointer = document.getElementById("ring-pointer");
    var readout = document.getElementById("ring-readout");
    if (!nodes.length || !pointer) { return; }
    var i = parseInt(pointer.dataset.start || "0", 10);
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function show() {
      var n = nodes[i % nodes.length];
      pointer.setAttribute("cx", n.dataset.x);
      pointer.setAttribute("cy", n.dataset.y);
      nodes.forEach(function (m) { m.classList.remove("on"); });
      n.classList.add("on");
      if (readout) {
        readout.textContent = n.dataset.label;
      }
    }
    show();
    if (!reduce) {
      setInterval(function () { i = (i + 1) % nodes.length; show(); }, 900);
    }
  }

  // ---------- Sidebar with the curved "bump" around the active icon ----------
  // The strip is an SVG path. Its right edge is a straight line except around the
  // active icon, where it bulges out (theme image A):
  //   straight edge → concave "fillet" cubic → convex cubic arc around the circle → tip
  //   → mirror image back → straight edge.
  // Every join has a matching tangent, so there are no corners:
  //   * the fillet leaves the edge vertically,
  //   * the fillet meets the arc along the arc's own tangent,
  //   * the arc reaches the tip vertically.
  var SB = {
    radius: 32,      // rounded left corners = panel radius
    gap: 10,         // space between the white circle and the bump outline
    angle: 52,       // degrees of arc (from the tip) that hug the circle on each side
    half: 64,        // half the bump's height: where it leaves the straight edge
    dotShift: 2,     // circle centre sits this far right of the strip edge
    duration: 400,
    storeKey: "pp-sidebar-from"
  };

  function n(v) { return Math.round(v * 100) / 100; }

  function sidebarPaths(y, height, w, dot, hasBump) {
    var r = SB.radius, h = SB.half;
    var body;                                           // the right edge, after "start at (w, 0)"
    if (!hasBump) {
      body = " V" + height;
    } else {
      y = Math.max(h, Math.min(height - h, y));        // keep the bump inside the strip
      var cx = w + SB.dotShift;                         // circle centre x
      var R = dot / 2 + SB.gap;                         // outline radius around the circle
      var t = SB.angle * Math.PI / 180;
      var sin = Math.sin(t), cos = Math.cos(t);
      var px = cx + R * cos, pyOff = R * sin;           // where the fillet meets the arc
      var tip = cx + R;
      var k = 4 / 3 * Math.tan(t / 4) * R;              // cubic control length for a circular arc
      var f1 = (h - pyOff) * 0.55;                      // fillet control along the edge
      var f2 = (px - w) * 0.55;                         // fillet control along the arc tangent

      var top = y - h, bottom = y + h;
      body = " V" + n(top) +
        // fillet (concave): vertical tangent at the edge → arc tangent (sin, cos) at P
        " C" + n(w) + " " + n(top + f1) + " " + n(px - f2 * sin) + " " + n(y - pyOff - f2 * cos) + " " + n(px) + " " + n(y - pyOff) +
        // arc (convex) from P to the tip
        " C" + n(px + k * sin) + " " + n(y - pyOff + k * cos) + " " + n(tip) + " " + n(y - k) + " " + n(tip) + " " + n(y) +
        " C" + n(tip) + " " + n(y + k) + " " + n(px + k * sin) + " " + n(y + pyOff - k * cos) + " " + n(px) + " " + n(y + pyOff) +
        " C" + n(px - f2 * sin) + " " + n(y + pyOff + f2 * cos) + " " + n(w) + " " + n(bottom - f1) + " " + n(w) + " " + n(bottom) +
        " V" + height;
    }
    var shape = "M" + r + " 0 H" + w + body +
      " H" + r + " A" + r + " " + r + " 0 0 1 0 " + (height - r) +
      " V" + r + " A" + r + " " + r + " 0 0 1 " + r + " 0 Z";
    return { shape: shape, edge: "M" + w + " 0" + body };
  }

  function initSidebar() {
    var nav = document.querySelector(".sidebar");
    if (!nav) { return; }
    var glass = nav.querySelector(".sb-glass");
    var fill = nav.querySelector(".sb-fill");
    var stroke = nav.querySelector(".sb-stroke");
    var indicator = nav.querySelector(".sb-indicator");
    var indicatorUse = indicator && indicator.querySelector("use");
    var links = Array.prototype.slice.call(nav.querySelectorAll(".side-btn"));
    if (!glass || !fill || !links.length) { return; }

    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    var mobile = window.matchMedia("(max-width: 900px)");

    // 1. Active item from the current URL ("/" only matches itself).
    var active = -1;
    links.forEach(function (a, i) {
      if (a.pathname === window.location.pathname) { active = i; }
    });
    links.forEach(function (a, i) {
      a.classList.toggle("active", i === active);
      if (i === active) { a.setAttribute("aria-current", "page"); } else { a.removeAttribute("aria-current"); }
    });
    if (active >= 0 && indicatorUse) {
      var src = links[active].querySelector("use");
      indicatorUse.setAttribute("href", src.getAttribute("href"));
    }

    function stripWidth() {
      return parseFloat(getComputedStyle(nav).getPropertyValue("--sb-w")) || 56;
    }
    function dotSize() {
      return parseFloat(getComputedStyle(nav).getPropertyValue("--sb-dot")) || 64;
    }
    function centreY(i) {
      var a = links[i];
      return a.offsetTop + a.offsetHeight / 2;
    }

    var currentY = active >= 0 ? centreY(active) : 0;
    function draw(y) {
      currentY = y;
      var w = stripWidth();
      var height = nav.clientHeight;
      var p = sidebarPaths(y, height, w, dotSize(), active >= 0);
      fill.setAttribute("d", p.shape);
      stroke.setAttribute("d", p.edge);
      glass.style.clipPath = "path('" + p.shape + "')";
      if (indicator && active >= 0) {
        var d = dotSize();
        var clamped = Math.max(SB.half, Math.min(height - SB.half, y));
        indicator.style.transform = "translate(" + (w + SB.dotShift - d / 2) + "px," + (clamped - d / 2) + "px)";
      }
    }

    function pop() {
      if (!indicator || reduce) { return; }
      indicator.classList.remove("pop");
      void indicator.offsetWidth;            // restart the CSS animation
      indicator.classList.add("pop");
    }

    var animating = false;
    function slide(fromY, toY) {
      var start = null;
      var done = false;
      animating = true;
      function ease(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }  // ease-in-out
      function finish() {
        if (done) { return; }
        done = true;
        animating = false;
        draw(toY);
        pop();
      }
      function step(now) {
        if (done) { return; }
        if (start === null) { start = now; }
        var t = Math.min(1, (now - start) / SB.duration);
        draw(fromY + (toY - fromY) * ease(t));
        if (t < 1) { window.requestAnimationFrame(step); } else { finish(); }
      }
      window.requestAnimationFrame(step);
      // Safety net: if animation frames are paused (hidden tab), still end on the right icon.
      window.setTimeout(finish, SB.duration + 250);
    }

    // 2. Where was the bump on the previous page?
    var from = null;
    try {
      from = sessionStorage.getItem(SB.storeKey);
      sessionStorage.removeItem(SB.storeKey);
    } catch (e) { from = null; }
    var fromIndex = from === null ? -1 : parseInt(from, 10);

    nav.classList.add("sb-ready");
    if (active >= 0 && fromIndex >= 0 && fromIndex < links.length && fromIndex !== active && !reduce && !mobile.matches) {
      draw(centreY(fromIndex));
      slide(centreY(fromIndex), centreY(active));
    } else {
      draw(active >= 0 ? centreY(active) : 0);
    }

    // 3. Remember where we are before leaving (sidebar clicks AND any other link).
    window.addEventListener("pagehide", function () {
      try { if (active >= 0) { sessionStorage.setItem(SB.storeKey, String(active)); } } catch (e) { /* storage off */ }
    });
    window.addEventListener("pageshow", function (e) {
      if (e.persisted) { draw(active >= 0 ? centreY(active) : 0); }   // back/forward cache
    });

    // 4. Redraw when the page height changes (charts load, window resizes).
    if (window.ResizeObserver) {
      new ResizeObserver(function () {
        if (!animating) { draw(active >= 0 ? centreY(active) : currentY); }
      }).observe(nav);
    }
  }

  // ---------- App shell: header glass + edge fades follow the inner scroll ----------
  function initScrollShell() {
    var area = document.getElementById("scroll-area");
    var bar = document.querySelector(".topbar");
    if (!area || !bar) { return; }
    var queued = false;

    function update() {
      queued = false;
      var top = area.scrollTop;
      var canScroll = area.scrollHeight - area.clientHeight > 1;
      var atEnd = area.scrollHeight - area.clientHeight - top <= 1;
      bar.classList.toggle("is-scrolled", canScroll && top > 2);
      area.classList.toggle("fade-top", canScroll && top > 2);
      area.classList.toggle("fade-bottom", canScroll && !atEnd);
    }
    function queue() {
      if (!queued) { queued = true; window.requestAnimationFrame(update); }
    }

    area.addEventListener("scroll", queue, { passive: true });
    window.addEventListener("resize", queue);
    if (window.ResizeObserver) {
      var ro = new ResizeObserver(queue);
      ro.observe(area);
      Array.prototype.forEach.call(area.children, function (child) { ro.observe(child); });
    }
    update();
  }

  return {
    COLORS: COLORS,
    initSidebar: initSidebar,
    initScrollShell: initScrollShell,
    initClock: initClock,
    batteryLine: batteryLine,
    lineDataset: lineDataset,
    barChart: barChart,
    barDataset: barDataset,
    initRingWalker: initRingWalker
  };
})();
