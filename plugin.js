// A second column of servers that is always there. Discord's own folders say what goes in it, so the
// order is the same on every computer. A folder can be sent back to the first column from its menu.
let folders = [];
let left = []; // folders that stay in the first column
const options = { lines: true, faces: false };
let watch;
// The menu names a folder with a prefix the list may leave out.
const bare = (id) => String(id).replace("discord-folder:", "");

const ok = (answer) => (answer && answer !== "unsupported" && "ok" in answer ? answer.ok : undefined);
const tag = (answer) => (answer && answer !== "unsupported" && "pending" in answer ? answer.pending.tag : undefined);
let asked;

function take(entries) {
  if (!Array.isArray(entries)) return;
  folders = entries.map((entry) => entry.folder?.id).filter(Boolean);
  draw();
}

function draw() {
  // A tile and a line on top, so its servers start where the first column's do.
  const items = [{ kind: "item", id: "top", label: "2", tooltip: "Segunda columna: ajustes" }, { kind: "divider" }];
  const top = items.length;
  for (const id of folders) {
    if (left.includes(bare(id))) continue;
    if (options.lines && items.length > top) items.push({ kind: "divider" });
    items.push({ kind: "folder", id });
  }
  yapfast.post("ui.set_column", { items, folder_faces: options.faces });
}

yapfast.register({
  activate() {
    const saved = ok(yapfast.call("storage.get", { key: "left" }));
    if (Array.isArray(saved)) left = saved;
    for (const key of Object.keys(options)) {
      const value = ok(yapfast.call("settings.get", { key }));
      if (typeof value === "boolean") options[key] = value;
    }
    watch = tag(yapfast.call("settings.on_change"));
    const answer = yapfast.call("servers.folders", {});
    asked = tag(answer);
    take(ok(answer));
  },
  deactivate() {
    yapfast.post("ui.clear_column");
  },
  input(input) {
    if (input.kind === "column_click" && input.id === "top") yapfast.post("ui.open_page", { page: "settings/plugins" });
    if (input.kind !== "menu" || input.action !== "move") return;
    const id = bare(input.target);
    left = left.includes(id) ? left.filter((one) => one !== id) : [...left, id];
    yapfast.post("storage.set", { key: "left", value: left });
    draw();
  },
  event({ events, results }) {
    for (const { call, answer } of results) {
      if (String(call) === asked) take(ok(answer));
      if (String(call) === watch) {
        Object.assign(options, ok(answer)?.changed);
        draw();
      }
    }
    for (const { kind, payload } of events) if (kind === "folders_change") take(payload.entries);
  },
});
