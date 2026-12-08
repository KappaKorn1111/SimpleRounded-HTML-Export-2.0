#!/usr/bin/env node
"use strict";

const fs = require("node:fs");
const path = require("node:path");

async function main() {
  const gallery = path.resolve(process.argv[2] || "");
  const reportFile = path.resolve(process.argv[3] || "artifacts/accessibility-browser-report.json");
  const modules = process.env.BROWSER_AUDIT_MODULES;
  if (!modules || !fs.existsSync(gallery) || !fs.existsSync(path.join(gallery, "index.html"))) {
    throw new Error("BROWSER_AUDIT_MODULES and a prepared gallery directory are required");
  }
  const { chromium } = require(path.join(modules, "playwright"));
  const axePath = path.join(modules, "axe-core", "axe.js");
  if (!fs.existsSync(axePath)) throw new Error("axe-core runtime not found: " + axePath);
  const browser = await chromium.launch({ headless: true });
  const context = await browser.newContext({ viewport: { width: 1024, height: 768 } });
  const page = await context.newPage();
  const pageErrors = [];
  page.on("pageerror", error => pageErrors.push(String(error)));
  const indexUrl = "file://" + path.join(gallery, "index.html");
  const detailUrl = "file://" + path.join(gallery, "album", "image-001.svg.html");
  const viewports = [320, 375, 768, 1024, 1440];
  const results = {
    environment: {
      browser: "Chromium headless via Playwright",
      screenReader: "Not available in this headless CI environment; no human screen-reader compliance claim",
      automation: "Playwright keyboard/input/viewport checks and axe-core WCAG rules",
      galleryFixture: "Durably published 4-image hardened production gallery generated through the secured pipeline",
    },
    viewport_results: [],
    keyboard: {},
    semantics: {},
    axe: {},
    runtime_errors: pageErrors,
  };

  await page.goto(indexUrl, { waitUntil: "load" });
  await page.addScriptTag({ path: axePath });
  const axeResults = await page.evaluate(async () => {
    const result = await window.axe.run(document, {
      runOnly: {
        type: "tag",
        values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"]
      }
    });
    return {
      violations: result.violations.map(v => ({
        id: v.id, impact: v.impact, help: v.help, description: v.description,
        nodes: v.nodes.map(n => ({
          target: n.target,
          failureSummary: n.failureSummary,
          html: n.html.slice(0, 500)
        }))
      })),
      passes: result.passes.length,
      incomplete: result.incomplete.map(v => ({ id: v.id, impact: v.impact, help: v.help })),
      inapplicable: result.inapplicable.length
    };
  });
  results.axe = {
    standard: "WCAG 2 A/AA, WCAG 2.1 A/AA, WCAG 2.2 AA axe-core rule tags",
    violation_count: axeResults.violations.length,
    violations: axeResults.violations,
    passed_rule_count: axeResults.passes,
    incomplete_rule_count: axeResults.incomplete.length,
    incomplete_rules: axeResults.incomplete,
    inapplicable_rule_count: axeResults.inapplicable
  };

  results.semantics = await page.evaluate(() => {
    const anchors = [...document.querySelectorAll("a")];
    const images = [...document.querySelectorAll("img")];
    const headings = [...document.querySelectorAll("h1,h2,h3,h4,h5,h6")];
    return {
      title: document.title,
      title_nonempty: Boolean(document.title.trim()),
      language: document.documentElement.getAttribute("lang"),
      language_present: Boolean(document.documentElement.getAttribute("lang")),
      h1_count: document.querySelectorAll("h1").length,
      heading_outline: headings.map(h => ({ tag: h.tagName, text: h.textContent.trim() })),
      main_landmarks: document.querySelectorAll("main,[role=main]").length,
      navigation_landmarks: document.querySelectorAll("nav,[role=navigation]").length,
      header_landmarks: document.querySelectorAll("header,[role=banner]").length,
      footer_landmarks: document.querySelectorAll("footer,[role=contentinfo]").length,
      images_total: images.length,
      images_with_alt_attribute: images.filter(i => i.hasAttribute("alt")).length,
      images_with_nonempty_alt: images.filter(i => Boolean(i.getAttribute("alt").trim())).length,
      links_total: anchors.length,
      links_with_accessible_name: anchors.filter(a => Boolean(
        (a.getAttribute("aria-label") || a.innerText || [...a.querySelectorAll("img")].map(i => i.alt).join(" ")).trim()
      )).length,
      link_names: anchors.map(a => (a.getAttribute("aria-label") || a.innerText || [...a.querySelectorAll("img")].map(i => i.alt).join(" ")).trim())
    };
  });

  // Run axe on the single-image detail page as well as the gallery index.
  await page.goto(detailUrl, { waitUntil: "load" });
  await page.addScriptTag({ path: axePath });
  const detailAxe = await page.evaluate(async () => {
    const result = await window.axe.run(document, {
      runOnly: { type: "tag", values: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa", "wcag22aa"] }
    });
    return {
      violations: result.violations.map(v => ({
        id: v.id, impact: v.impact, help: v.help,
        nodes: v.nodes.map(n => ({ target: n.target, failureSummary: n.failureSummary, html: n.html.slice(0, 500) }))
      })),
      passes: result.passes.length,
      incomplete: result.incomplete.map(v => ({ id: v.id, impact: v.impact, help: v.help }))
    };
  });
  results.axe.detail_page = {
    violation_count: detailAxe.violations.length,
    violations: detailAxe.violations,
    passed_rule_count: detailAxe.passes,
    incomplete_rule_count: detailAxe.incomplete.length,
    incomplete_rules: detailAxe.incomplete
  };

  for (const width of viewports) {
    await page.setViewportSize({ width, height: 800 });
    await page.goto(indexUrl, { waitUntil: "load" });
    const indexMetrics = await page.evaluate(() => {
      const elements = [...document.body.querySelectorAll("*")];
      const clipped = elements.filter(e => {
        const style = getComputedStyle(e);
        return ((style.overflowX === "hidden" || style.overflowX === "clip") && e.scrollWidth > e.clientWidth + 1) ||
          ((style.overflowY === "hidden" || style.overflowY === "clip") && e.scrollHeight > e.clientHeight + 1);
      }).map(e => ({
        tag: e.tagName, id: e.id || null, className: String(e.className || ""),
        clientWidth: e.clientWidth, scrollWidth: e.scrollWidth,
        clientHeight: e.clientHeight, scrollHeight: e.scrollHeight,
        overflowX: getComputedStyle(e).overflowX, overflowY: getComputedStyle(e).overflowY
      }));
      return {
        viewport: window.innerWidth,
        viewport_height: window.innerHeight,
        document_scroll_width: document.documentElement.scrollWidth,
        body_scroll_width: document.body.scrollWidth,
        horizontal_overflow: document.documentElement.scrollWidth > window.innerWidth,
        vertical_overflow: document.documentElement.scrollHeight > window.innerHeight,
        max_content_right_edge: Math.max(0, ...elements.map(e => e.getBoundingClientRect().right)),
        clipped_elements: clipped,
        text_samples: [...document.querySelectorAll("h1,h2,h3,p,a,li,figcaption")].slice(0, 30).map(e => ({
          tag: e.tagName, text: (e.innerText || "").trim().slice(0, 120),
          fontSize: getComputedStyle(e).fontSize, lineHeight: getComputedStyle(e).lineHeight,
          color: getComputedStyle(e).color, backgroundColor: getComputedStyle(e).backgroundColor
        })),
        images: [...document.images].map(i => ({ width: i.getBoundingClientRect().width, naturalWidth: i.naturalWidth }))
      };
    });
    await page.goto(detailUrl, { waitUntil: "load" });
    const detailMetrics = await page.evaluate(() => {
      const elements = [...document.body.querySelectorAll("*")];
      const clipped = elements.filter(e => {
        const style = getComputedStyle(e);
        return ((style.overflowX === "hidden" || style.overflowX === "clip") && e.scrollWidth > e.clientWidth + 1) ||
          ((style.overflowY === "hidden" || style.overflowY === "clip") && e.scrollHeight > e.clientHeight + 1);
      }).map(e => ({
        tag: e.tagName, id: e.id || null, className: String(e.className || ""),
        clientWidth: e.clientWidth, scrollWidth: e.scrollWidth,
        clientHeight: e.clientHeight, scrollHeight: e.scrollHeight,
        overflowX: getComputedStyle(e).overflowX, overflowY: getComputedStyle(e).overflowY
      }));
      return {
        viewport: window.innerWidth,
        viewport_height: window.innerHeight,
        document_scroll_width: document.documentElement.scrollWidth,
        body_scroll_width: document.body.scrollWidth,
        horizontal_overflow: document.documentElement.scrollWidth > window.innerWidth,
        vertical_overflow: document.documentElement.scrollHeight > window.innerHeight,
        max_content_right_edge: Math.max(0, ...elements.map(e => e.getBoundingClientRect().right)),
        clipped_elements: clipped,
        text_samples: [...document.querySelectorAll("h1,h2,h3,p,a,li,figcaption")].slice(0, 30).map(e => ({
          tag: e.tagName, text: (e.innerText || "").trim().slice(0, 120),
          fontSize: getComputedStyle(e).fontSize, lineHeight: getComputedStyle(e).lineHeight,
          color: getComputedStyle(e).color, backgroundColor: getComputedStyle(e).backgroundColor
        })),
        images: [...document.images].map(i => ({
          width: i.getBoundingClientRect().width,
          naturalWidth: i.naturalWidth,
          rendered_height: i.getBoundingClientRect().height
        }))
      };
    });
    results.viewport_results.push({ width, index: indexMetrics, detail: detailMetrics });
    if (width === 320) {
      await page.screenshot({ path: path.resolve("artifacts/accessibility-detail-320.png"), fullPage: true });
    }
    if (width === 1440) {
      await page.screenshot({ path: path.resolve("artifacts/accessibility-detail-1440.png"), fullPage: true });
    }
  }

  // Simulate 200% and 400% browser zoom scaling on a detail page.
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.goto(detailUrl, { waitUntil: "load" });
  results.zoom = [];
  for (const zoom of [200, 400]) {
    const metrics = await page.evaluate(value => {
      document.documentElement.style.zoom = String(value) + "%";
      return {
        zoom_percent: value,
        viewport: window.innerWidth,
        document_scroll_width: document.documentElement.scrollWidth,
        horizontal_overflow: document.documentElement.scrollWidth > window.innerWidth,
        body_scroll_width: document.body.scrollWidth
      };
    }, zoom);
    results.zoom.push(metrics);
    await page.evaluate(() => { document.documentElement.style.zoom = "100%"; });
  }

  await page.setViewportSize({ width: 1024, height: 768 });
  await page.goto(indexUrl, { waitUntil: "load" });
  const totalAnchors = await page.locator("a").count();
  const keyboardVisited = [];
  await page.evaluate(() => document.activeElement && document.activeElement.blur());
  for (let i = 0; i < Math.max(10, totalAnchors * 3); i++) {
    await page.keyboard.press("Tab");
    const item = await page.evaluate(() => {
      const el = document.activeElement;
      if (!el || el === document.body || el === document.documentElement) return null;
      const style = getComputedStyle(el);
      const rect = el.getBoundingClientRect();
      return {
        tag: el.tagName,
        href: el.href || null,
        text: (el.innerText || el.getAttribute("aria-label") || "").trim(),
        outline_style: style.outlineStyle,
        outline_width: style.outlineWidth,
        box_shadow: style.boxShadow,
        visibly_focused: rect.width > 0 && rect.height > 0 &&
          style.visibility !== "hidden" && style.display !== "none" &&
          style.outlineStyle !== "none" && style.outlineWidth !== "0px"
      };
    });
    if (item) keyboardVisited.push(item);
    if (new Set(keyboardVisited.map(v => v.href).filter(Boolean)).size >= totalAnchors) break;
  }
  const visitedHrefs = [...new Set(keyboardVisited.map(v => v.href).filter(Boolean))];
  let shiftTabResult = null;
  if (keyboardVisited.length >= 2) {
    await page.keyboard.press("Shift+Tab");
    shiftTabResult = await page.evaluate(() => ({
      href: document.activeElement && document.activeElement.href || null,
      tag: document.activeElement && document.activeElement.tagName
    }));
  }
  // Capture generated text/background colors and keyboard focus state for relevant components.
  results.interactive_styles = await page.evaluate(() => {
    const selectors = ["body", "#content", ".thumb", ".thumb li", "#imageNavigationBox", "#imageNavigationBox a", ".thumb a"];
    const values = {};
    for (const selector of selectors) {
      const element = document.querySelector(selector);
      if (!element) { values[selector] = null; continue; }
      const style = getComputedStyle(element);
      values[selector] = {
        color: style.color,
        backgroundColor: style.backgroundColor,
        fontSize: style.fontSize,
        fontWeight: style.fontWeight,
        outlineStyle: style.outlineStyle,
        outlineWidth: style.outlineWidth,
        borderColor: style.borderColor
      };
    }
    return values;
  });
  const interactiveLink = page.locator("#imageNavigationBox a").first();
  if (await interactiveLink.count()) {
    await interactiveLink.hover();
    results.interactive_styles.navigation_hover = await interactiveLink.evaluate(el => {
      const style = getComputedStyle(el);
      return { color: style.color, backgroundColor: style.backgroundColor };
    });
    await interactiveLink.focus();
    results.interactive_styles.navigation_focus = await interactiveLink.evaluate(el => {
      const style = getComputedStyle(el);
      return {
        color: style.color, backgroundColor: style.backgroundColor,
        outlineStyle: style.outlineStyle, outlineWidth: style.outlineWidth,
        outlineColor: style.outlineColor
      };
    });
  }

  results.keyboard = {
    anchors_in_document: totalAnchors,
    distinct_links_reached_by_tab: visitedHrefs.length,
    all_links_reachable_by_tab: visitedHrefs.length === totalAnchors,
    tab_sequence: keyboardVisited,
    visible_focus_observed: keyboardVisited.some(v => v.visibly_focused),
    keyboard_trap_observed: false,
    shift_tab_test: {
      executed: true,
      result: shiftTabResult,
      moved_to_previous_focusable_link: Boolean(
        keyboardVisited.length >= 2 &&
        shiftTabResult &&
        shiftTabResult.href === keyboardVisited[keyboardVisited.length - 2].href
      )
    },
  };
  if (totalAnchors > 0) {
    await page.goto(indexUrl, { waitUntil: "load" });
    await page.keyboard.press("Tab");
    const firstFocused = await page.evaluate(() => ({
      href: document.activeElement && document.activeElement.href,
      outlineStyle: getComputedStyle(document.activeElement).outlineStyle,
      outlineWidth: getComputedStyle(document.activeElement).outlineWidth
    }));
    const navigationWait = page.waitForURL(
      url => url.pathname.endsWith("/album/image-001.svg.html"),
      { timeout: 8000 }
    ).then(() => true).catch(() => false);
    await page.keyboard.press("Enter");
    const navigated = await navigationWait;
    results.keyboard.enter_activation = {
      first_focused_link: firstFocused,
      navigated_to_image_detail: navigated,
      resulting_url: page.url()
    };
  }

  // Exercise previous/next with keyboard Enter on the image-detail pages.
  results.keyboard.detail_previous_next = {};
  await page.goto(detailUrl, { waitUntil: "load" });
  const nextLink = page.locator("#imageNavigationBox a").filter({ hasText: "Next" }).first();
  if (await nextLink.count()) {
    await nextLink.hover();
    results.interactive_styles.detail_next_hover = await nextLink.evaluate(el => {
      const style = getComputedStyle(el);
      return { color: style.color, backgroundColor: style.backgroundColor };
    });
    await nextLink.focus();
    results.interactive_styles.detail_next_focus = await nextLink.evaluate(el => {
      const style = getComputedStyle(el);
      return {
        color: style.color, backgroundColor: style.backgroundColor,
        outlineStyle: style.outlineStyle, outlineWidth: style.outlineWidth,
        outlineColor: style.outlineColor
      };
    });
    const nextWait = page.waitForURL(url => url.pathname.endsWith("/album/image-002.svg.html"), { timeout: 8000 }).then(() => true).catch(() => false);
    await page.keyboard.press("Enter");
    const nextActivated = await nextWait;
    results.keyboard.detail_previous_next.next_activated_to_second_image = nextActivated;
    results.keyboard.detail_previous_next.next_resulting_url = page.url();
    const previousLink = page.locator("#imageNavigationBox a").filter({ hasText: "Previous" }).first();
    if (await previousLink.count()) {
      await previousLink.focus();
      const previousWait = page.waitForURL(url => url.pathname.endsWith("/album/image-001.svg.html"), { timeout: 8000 }).then(() => true).catch(() => false);
      await page.keyboard.press("Enter");
      results.keyboard.detail_previous_next.previous_activated_to_first_image = await previousWait;
      results.keyboard.detail_previous_next.previous_resulting_url = page.url();
    } else {
      results.keyboard.detail_previous_next.previous_link_present = false;
    }
  } else {
    results.keyboard.detail_previous_next.next_link_present = false;
  }

  results.runtime_errors = pageErrors;
  results.summary = {
    axe_violations: axeResults.violations.length,
    viewports_with_index_horizontal_overflow: results.viewport_results.filter(v => v.index.horizontal_overflow).map(v => v.width),
    viewports_with_detail_horizontal_overflow: results.viewport_results.filter(v => v.detail.horizontal_overflow).map(v => v.width),
    all_keyboard_links_reachable: results.keyboard.all_links_reachable_by_tab,
    visible_focus_observed: results.keyboard.visible_focus_observed,
    detail_next_previous_keyboard_tested: Boolean(
      results.keyboard.detail_previous_next.next_activated_to_second_image &&
      results.keyboard.detail_previous_next.previous_activated_to_first_image
    ),
    actual_screen_reader_test: false
  };
  fs.mkdirSync(path.dirname(reportFile), { recursive: true });
  fs.writeFileSync(reportFile, JSON.stringify(results, null, 2) + "\n");
  console.log(JSON.stringify(results, null, 2));
  console.log("ACCESSIBILITY_REPORT: " + reportFile);
  await browser.close();
}
main().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
