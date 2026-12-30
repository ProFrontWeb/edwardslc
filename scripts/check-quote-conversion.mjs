import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import test from "node:test";
import vm from "node:vm";

const source = readFileSync(new URL("../src/pages/contact.astro", import.meta.url), "utf8");
const scripts = [...source.matchAll(/<script\s+is:inline>([\s\S]*?)<\/script>/g)].map(match => match[1]);
const tag = scripts.find(script => script.includes("window.dataLayer"));
const submission = scripts.find(script => script.includes('jQuery("#form").on("submit"'));
assert.ok(tag && submission, "Expected contact tag and form scripts");

function harness({ tagAvailable = true } = {}) {
  const values = {
    first_name: "Example", last_name: "Name", email: "test@example.invalid",
    phone_number: "5550100", address: "Test address", budget: "Test budget",
  };
  const requests = [];
  const nodes = new Map();
  let resetCount = 0;
  const form = {
    action: "https://api.web3forms.com/submit", method: "POST",
    reset() { resetCount++; },
  };
  const document = {
    getElementById(id) {
      return id === "form-success-message" ? { scrollIntoView() {} } : { value: values[id] };
    },
  };
  function jQuery(selector) {
    if (selector === document) return { ready(fn) { fn(); } };
    if (!nodes.has(selector)) {
      const handlers = new Map();
      nodes.set(selector, {
        handlers, disabled: false, visible: true, message: "",
        on(type, handler) { handlers.set(type, handler); return this; },
        text(message) { this.message = message; return this; },
        hide() { this.visible = false; return this; },
        show() { this.visible = true; return this; },
        css(key, value) { if (key === "display") this.visible = value !== "none"; return this; },
        prop(key, value) { this[key] = value; return this; },
      });
    }
    return nodes.get(selector);
  }
  jQuery.ajax = request => requests.push(request);
  const context = { document, jQuery, FormData: class {} };
  context.window = context;
  vm.createContext(context);
  vm.runInContext(tag, context);
  if (!tagAvailable) context.gtag = undefined;
  vm.runInContext(submission, context);
  const conversions = () => context.dataLayer.filter(args => args[0] === "event" && args[1] === "conversion");
  const submit = () => jQuery("#form").handlers.get("submit").call(form, { preventDefault() {} });
  const click = () => jQuery("#contact-submit-button").handlers.get("click")?.();
  const complete = (response, index = requests.length - 1) => requests[index].complete(response);
  return { values, requests, conversions, submit, click, complete, jQuery, resetCount: () => resetCount };
}

test("page load and button click emit no conversion; form validation failure sends nothing", () => {
  const h = harness();
  assert.equal(h.conversions().length, 0);
  h.click();
  assert.equal(h.conversions().length, 0);
  h.values.first_name = "";
  h.submit();
  assert.equal(h.requests.length, 0);
  assert.equal(h.conversions().length, 0);
});

test("a confirmed Web3Forms success emits exactly one conversion and guards duplicate submission", () => {
  const h = harness();
  h.submit();
  h.submit();
  h.click();
  assert.equal(h.requests.length, 1);
  assert.equal(h.jQuery("#contact-submit-button").disabled, true);
  assert.equal(h.conversions().length, 0);
  const ok = { status: 200, responseJSON: { success: true } };
  h.complete(ok);
  h.complete(ok);
  h.submit();
  assert.equal(h.conversions().length, 1);
  assert.equal(h.requests.length, 1);
  assert.equal(h.resetCount(), 1);
  assert.equal(h.conversions()[0][2].send_to, "AW-18132266056/kQ7uCL335LAcEMjYkcZD");
  assert.deepEqual(Object.keys(h.conversions()[0][2]).sort(), ["currency", "send_to", "value"]);
});

test("HTTP and application failures never convert; the form can retry successfully", () => {
  const h = harness();
  const failures = [
    { status: 400, responseJSON: { success: false, message: "CAPTCHA failed" } },
    { status: 500, responseJSON: { success: true } },
    { status: 200, responseJSON: { success: false } },
    { status: 200, responseJSON: {} },
    { status: 200, responseJSON: { success: "true" } },
    { status: 200, responseText: "not JSON" },
    { status: 0 },
  ];
  for (const failure of failures) {
    h.submit();
    h.complete(failure);
    assert.equal(h.conversions().length, 0);
    assert.equal(h.resetCount(), 0);
    assert.equal(h.jQuery("#contact-submit-button").disabled, false);
  }
  h.submit();
  h.complete({ status: 200, responseText: '{"success":true}' });
  assert.equal(h.conversions().length, 1);
  assert.equal(h.resetCount(), 1);
});

test("successful quote still completes when the Google Ads tag is unavailable", () => {
  const h = harness({ tagAvailable: false });
  h.submit();
  h.complete({ status: 200, responseJSON: { success: true } });
  assert.equal(h.resetCount(), 1);
  assert.equal(h.jQuery("#form-success-message").visible, true);
  assert.equal(h.conversions().length, 0);
});

test("the review wireframe stays free of form requests and advertising tags", () => {
  const preview = readFileSync(new URL("../docs/2027-wireframe/contact/index.html", import.meta.url), "utf8");
  const interactions = readFileSync(new URL("../docs/2027-wireframe/assets/site.js", import.meta.url), "utf8");
  assert.doesNotMatch(preview, /googletagmanager\.com|api\.web3forms\.com|gtag\s*\(/);
  assert.doesNotMatch(interactions, /\b(?:fetch|gtag|XMLHttpRequest)\s*\(/);
  assert.match(interactions, /no request was sent/i);
});
