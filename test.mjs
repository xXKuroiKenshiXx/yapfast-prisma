// node test.mjs: the plugin with a stand-in for Yapfast.
import assert from "node:assert";
import { readFileSync } from "node:fs";
let plugin, posts = [], store = {};
const yapfast = {
  register: (p) => (plugin = p),
  post: (method, body) => { posts.push([method, body]); if (method === "storage.set") store[body.key] = body.value; },
  call: (method, body) => method === "storage.get" ? { ok: store[body.key] ?? null } : method === "settings.get" ? { ok: null }
    : { pending: { tag: method === "servers.folders" ? "1" : "2" } },
};
const start = () => { new Function("yapfast", readFileSync(new URL("plugin.js", import.meta.url), "utf8"))(yapfast); plugin.activate(); };
const shown = () => posts.at(-1)[1].items.slice(2).map((i) => i.id ?? "-").join(" ");
const list = [{ servers: ["9"] }, { folder: { id: "a" }, servers: ["1"] }, { folder: { id: "b" }, servers: ["2"] }];
const answer = (call, value) => plugin.event({ events: [], results: [{ call, answer: { ok: value } }] });
start(); answer(1, list); assert.equal(shown(), "a - b");
assert.deepEqual(posts.at(-1)[1].items.slice(0, 2).map((i) => i.kind), ["item", "divider"], "a head like the first column's");
plugin.input({ kind: "column_click", entry: "item", id: "top" }); assert.equal(posts.pop()[1].page, "settings/plugins");
plugin.input({ kind: "menu", action: "move", target: "discord-folder:a" }); assert.equal(shown(), "b");
start(); answer(1, list); assert.equal(shown(), "b", "remembered after a restart");
plugin.input({ kind: "menu", action: "move", target: "a" }); assert.equal(shown(), "a - b");
answer(2, { changed: { lines: false } }); assert.equal(shown(), "a b");
plugin.event({ events: [{ kind: "folders_change", payload: { entries: [list[2], list[1]] } }], results: [] }); assert.equal(shown(), "b a");
plugin.deactivate(); assert.equal(posts.at(-1)[0], "ui.clear_column");
console.log("ok");
