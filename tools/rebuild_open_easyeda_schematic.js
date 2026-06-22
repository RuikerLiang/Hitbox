const http = require("http");

const PORT = 49620;

const LEFT = {
  title: "pcb-hitbox-joy-left-100x100 schematic",
  notes: [
    "CN1 pin order: 1:GND 2:LEFT 3:RIGHT 4:DOWN 5:UP",
    "J1 is 12-pin FFC, 1:1 to right board",
    "Left board has no RP2040-Zero",
  ],
  blocks: [
    {
      ref: "CN1",
      name: "JST-XH 5Pin joystick",
      pins: [
        ["1", "POWER_GND", "GND"],
        ["2", "LEFT", "LEFT"],
        ["3", "RIGHT", "RIGHT"],
        ["4", "DOWN", "DOWN"],
        ["5", "UP", "UP"],
      ],
    },
    {
      ref: "J1",
      name: "12Pin FFC to right board",
      pins: [
        ["1", "POWER_GND", "GND"],
        ["2", "LEFT", "LEFT"],
        ["3", "RIGHT", "RIGHT"],
        ["4", "DOWN", "DOWN"],
        ["5", "UP", "UP"],
        ["6", "OPT1", "OPT1"],
        ["7", "OPT2", "OPT2"],
        ["8", "OPT3", "OPT3"],
        ["9", "OPT4", "OPT4"],
        ["10", "OPT5", "OPT5"],
        ["11", "OPT6", "OPT6"],
        ["12", "POWER_GND", "GND"],
      ],
    },
    {
      ref: "SW",
      name: "Left switches, other side to POWER_GND",
      pins: [
        ["SW7", "LEFT", "direction left"],
        ["SW9", "RIGHT", "direction right"],
        ["SW8", "DOWN", "direction down"],
        ["SW18", "UP", "direction up"],
        ["SW1", "OPT1", "aux 1"],
        ["SW2", "OPT2", "aux 2"],
        ["SW3", "OPT3", "aux 3"],
        ["SW4", "OPT4", "aux 4"],
        ["SW5", "OPT5", "aux 5"],
        ["SW6", "OPT6", "aux 6"],
      ],
    },
  ],
};

const RIGHT = {
  title: "pcb-hitbox-joy-right-100x100 schematic",
  notes: [
    "A1 is RP2040-Zero, intended for bottom side placement",
    "OLED VCC connects to 3V3, not 5V",
    "J1 is 12-pin FFC, 1:1 to left board",
  ],
  blocks: [
    {
      ref: "J1",
      name: "12Pin FFC from left board",
      pins: [
        ["1", "POWER_GND", "GND"],
        ["2", "LEFT", "LEFT"],
        ["3", "RIGHT", "RIGHT"],
        ["4", "DOWN", "DOWN"],
        ["5", "UP", "UP"],
        ["6", "OPT1", "OPT1"],
        ["7", "OPT2", "OPT2"],
        ["8", "OPT3", "OPT3"],
        ["9", "OPT4", "OPT4"],
        ["10", "OPT5", "OPT5"],
        ["11", "OPT6", "OPT6"],
        ["12", "POWER_GND", "GND"],
      ],
    },
    {
      ref: "A1",
      name: "RP2040-Zero module pads used",
      pins: [
        ["1", "OLED_SDA", "OLED SDA"],
        ["2", "OLED_SCL", "OLED SCL"],
        ["3", "L1", "button L1"],
        ["4", "L2", "button L2"],
        ["5", "R1", "button R1"],
        ["6", "R2", "button R2"],
        ["7", "TRIANGLE", "button triangle"],
        ["8", "CIRCLE", "button circle"],
        ["9", "SQUARE", "button square"],
        ["10", "CROSS", "button cross"],
        ["11", "UP", "from FFC"],
        ["12", "RIGHT", "from FFC"],
        ["13", "DOWN", "from FFC"],
        ["14", "LEFT", "from FFC"],
        ["15", "OPT1", "from FFC"],
        ["16", "OPT2", "from FFC"],
        ["17", "OPT3", "from FFC"],
        ["18", "OPT4", "from FFC"],
        ["19", "OPT5", "from FFC"],
        ["20", "OPT6", "from FFC"],
        ["21", "3V3", "OLED power"],
        ["23", "POWER_GND", "ground"],
      ],
    },
    {
      ref: "OLED1",
      name: "0.91 inch SSD1306 I2C OLED",
      pins: [
        ["GND", "POWER_GND", "GND"],
        ["VCC", "3V3", "3.3V only"],
        ["SCL", "OLED_SCL", "I2C clock"],
        ["SDA", "OLED_SDA", "I2C data"],
      ],
    },
    {
      ref: "SW",
      name: "Right switches, other side to POWER_GND",
      pins: [
        ["SW13", "L1", "L1"],
        ["SW17", "L2", "L2"],
        ["SW12", "R1", "R1"],
        ["SW16", "R2", "R2"],
        ["SW11", "TRIANGLE", "triangle"],
        ["SW15", "CIRCLE", "circle"],
        ["SW10", "SQUARE", "square"],
        ["SW14", "CROSS", "cross"],
      ],
    },
  ],
};

function requestJson(path, body) {
  return new Promise((resolve, reject) => {
    const raw = body ? JSON.stringify(body) : "";
    const req = http.request(
      {
        hostname: "127.0.0.1",
        port: PORT,
        path,
        method: body ? "POST" : "GET",
        headers: body
          ? {
              "Content-Type": "application/json",
              "Content-Length": Buffer.byteLength(raw),
            }
          : {},
      },
      (res) => {
        let data = "";
        res.setEncoding("utf8");
        res.on("data", (chunk) => (data += chunk));
        res.on("end", () => {
          try {
            const parsed = JSON.parse(data);
            if (res.statusCode >= 400) {
              reject(new Error(`${res.statusCode}: ${data}`));
            } else {
              resolve(parsed);
            }
          } catch (err) {
            reject(new Error(`Invalid JSON response: ${data}`));
          }
        });
      }
    );
    req.on("error", reject);
    if (body) req.write(raw);
    req.end();
  });
}

function buildEdaCode(sideData) {
  return `
const side = ${JSON.stringify(sideData)};
const project = await eda.dmt_Project.getCurrentProjectInfo();
const page = project.data[0].schematic.page[0];
const tab = await eda.dmt_EditorControl.openDocument(page.uuid);
await eda.dmt_EditorControl.activateDocument(tab);
async function clear(api, label) {
  try {
    const ids = await api.getAllPrimitiveId();
    if (ids && ids.length) await api.delete(ids);
    return [label, ids ? ids.length : 0];
  } catch (err) {
    return [label, "skip:" + err.message];
  }
}
const cleared = [];
cleared.push(await clear(eda.sch_PrimitiveText, "text"));
cleared.push(await clear(eda.sch_PrimitiveWire, "wire"));
cleared.push(await clear(eda.sch_PrimitiveRectangle, "rectangle"));
async function addText(x, y, value, size = 11, bold = false) {
  return await eda.sch_PrimitiveText.create(x, y, value, 0, null, null, size, bold, false, false, undefined);
}
async function addRect(x, y, w, h) {
  return await eda.sch_PrimitiveRectangle.create(x, y, w, h, 0, 0, null, null, null, null, null);
}
async function addWire(net, x1, y1, x2, y2) {
  try {
    return await eda.sch_PrimitiveWire.create([x1, y1, x2, y2], net, null, null, null);
  } catch (err) {
    await addText(x1, y1 - 6, "NET " + net, 9, false);
    return undefined;
  }
}
await addText(60, 44, side.title, 18, true);
let noteY = 76;
for (const note of side.notes) {
  await addText(70, noteY, "- " + note, 10, false);
  noteY += 20;
}
const colX = [60, 430];
const yAtCol = [150, 150];
for (let i = 0; i < side.blocks.length; i++) {
  const block = side.blocks[i];
  const col = i % 2;
  const x = colX[col];
  const y = yAtCol[col];
  const rowH = 20;
  const h = 68 + rowH * block.pins.length;
  await addRect(x, y, 340, h);
  await addText(x + 10, y + 22, block.ref + "  " + block.name, 12, true);
  await addText(x + 10, y + 48, "Pin", 10, true);
  await addText(x + 82, y + 48, "Net", 10, true);
  await addText(x + 218, y + 48, "Meaning", 10, true);
  for (let r = 0; r < block.pins.length; r++) {
    const [pin, net, meaning] = block.pins[r];
    const yy = y + 70 + rowH * r;
    await addText(x + 10, yy, String(pin), 9, false);
    await addText(x + 82, yy, net, 9, false);
    await addText(x + 218, yy, meaning, 9, false);
    await addWire(net, x + 70, yy + 1, x + 205, yy + 1);
  }
  yAtCol[col] += h + 34;
}
const textIds = await eda.sch_PrimitiveText.getAllPrimitiveId();
const wireIds = await eda.sch_PrimitiveWire.getAllPrimitiveId();
const rectIds = await eda.sch_PrimitiveRectangle.getAllPrimitiveId();
const saved = await eda.sch_Document.save(page.uuid);
await eda.dmt_EditorControl.zoomToAllPrimitives(tab);
return { project: project.friendlyName, pageUuid: page.uuid, cleared, textCount: textIds.length, wireCount: wireIds.length, rectCount: rectIds.length, saved };
`;
}

async function main() {
  const windows = await requestJson("/eda-windows");
  const report = [];
  for (const win of windows.windows || []) {
    if (!win.connected) continue;
    const info = await requestJson("/execute", {
      windowId: win.windowId,
      code: "return await eda.dmt_Project.getCurrentProjectInfo();",
    });
    const name = info.result.friendlyName || "";
    const side = name.includes("left") ? LEFT : name.includes("right") ? RIGHT : null;
    if (!side) continue;
    const result = await requestJson("/execute", {
      windowId: win.windowId,
      code: buildEdaCode(side),
    });
    report.push({ windowId: win.windowId, result: result.result });
  }
  console.log(JSON.stringify(report, null, 2));
}

main().catch((err) => {
  console.error(err.stack || err.message);
  process.exit(1);
});
