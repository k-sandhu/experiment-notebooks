import fs from "node:fs/promises";
import path from "node:path";
import { FileBlob, SpreadsheetFile, Workbook } from "@oai/artifact-tool";

const font = "Helvetica Neue";
const currency = '#,##0.00;(#,##0.00);0.00';
const width = [2.83, 25, 20, 19, 18, 19, 19, 25, 21];
const [mode, payloadPath, folder, work] = process.argv.slice(2);
const payload = JSON.parse(await fs.readFile(payloadPath, "utf8"));

function tableBlock(sheet, grid) {
  const range = sheet.getRangeByIndexes(grid.row - 1, 1, grid.data.length, grid.data[0].length);
  range.values = grid.data;
  const header = range.getRow(0);
  header.format.fill = "#233B50";
  header.format.font = { name: font, color: "#FFFFFF", bold: true, size: 10 };
  header.format.horizontalAlignment = "center";
}

function writeLiteral(sheet, address, value) {
  const range = sheet.getRange(address);
  range.values = [[value]];
}

function author(item) {
  const book = Workbook.create();
  for (const spec of item.sheets) book.worksheets.add(spec.name);
  for (const spec of item.sheets) {
    const sheet = book.worksheets.getItem(spec.name);
    sheet.showGridLines = false;
    const body = sheet.getRange("A1:I" + spec.lastRow);
    body.format.font = { name: font, size: 10, color: "#233B50" };
    body.format.verticalAlignment = "center";
    body.format.rowHeight = 14;
    width.forEach((value, i) => { body.getColumn(i).format.columnWidth = value; });
    if (spec.wideLabel) body.getColumn(1).format.columnWidth = 31;
    sheet.getRange("B2:I2").format.borders = { bottom: { style: "thin", color: "#A7BDCA" } };
    writeLiteral(sheet, "B2", spec.title);
    sheet.getRange("B2").format.font = { name: font, size: 14, bold: true, color: "#233B50" };
    sheet.getRange("B2").format.rowHeight = 20;
    writeLiteral(sheet, "B3", spec.name);
    for (const grid of spec.grids) tableBlock(sheet, grid);
    for (const band of spec.bands || []) {
      sheet.getRange(band).setNumberFormat(currency);
    }
    for (const [address, value] of Object.entries(spec.cells || {})) writeLiteral(sheet, address, value);
    for (const formulas of spec.formulas || []) {
      sheet.getRange(formulas.range).formulas = formulas.data;
    }
    if (spec.dateBand) sheet.getRange(spec.dateBand).setNumberFormat("yyyy-mm-dd");
    if (spec.editable) sheet.getRange(spec.editable).format.fill = "#FFF1C9";
    if (spec.panes) sheet.freezePanes.freezeRows(spec.panes);
    if (spec.table) {
      const table = sheet.tables.add(spec.table, true, "ActivityRecords");
      table.style = "TableStyleMedium2";
      table.showFilterButton = true;
    }
    if (spec.validation) {
      sheet.getRange(spec.validation).dataValidation = { rule: { type: "list", values: ["Posted", "Cancelled", "Held"] } };
    }
    if (spec.highlight) {
      sheet.getRange(spec.highlight).conditionalFormats.add("cellIs", {
        operator: "lessThan", formula: 0, format: { fill: "#FCE1DF", font: { color: "#8E2724" } },
      });
    }
    if (spec.merge) sheet.mergeCells(spec.merge);
    if (spec.chart) {
      const chart = sheet.charts.add("bar", sheet.getRange(spec.chart));
      chart.title = item.chartTitle;
      chart.titleTextStyle.typeface = font;
      chart.titleTextStyle.fontSize = 12;
      chart.hasLegend = false;
      if (item.compact) chart.setPosition("K5", "Q16");
      else chart.setPosition("E5", "K16");
      chart.xAxis = { axisType: "textAxis" };
      chart.yAxis = { numberFormatCode: "#,##0", numberFormatSourceLinked: false };
    }
  }
  if (item.definedName) {
    const sheet = book.worksheets.getItem(item.definedName.sheet);
    book.names.add("ReviewLimit", sheet.getRange("F6"));
  }
  return book;
}

function edit(book, op) {
  const sheet = book.worksheets.getItem(op.sheet);
  if (op.value === null) sheet.getRange(op.address).clear({ applyTo: "contents" });
  else if (op.formula) sheet.getRange(op.address).formulas = [[op.value]];
  else writeLiteral(sheet, op.address, op.value);
}

function observe(book, outputs) {
  book.recalculate();
  return outputs.map(({ sheet, address }) => {
    const cell = book.worksheets.getItem(sheet).getRange(address);
    return { sheet, address, value: cell.values[0][0], formula: cell.formulas[0][0] };
  });
}

async function inspectSaved(filename, item) {
  const book = await SpreadsheetFile.importXlsx(await FileBlob.load(filename));
  const values = observe(book, item.outputs);
  const probes = [];
  for (const scenario of item.probes) {
    for (const op of scenario.edits) edit(book, op);
    probes.push(observe(book, item.outputs));
    for (const op of scenario.restore) edit(book, op);
  }
  const recovered = observe(book, item.outputs);
  return { values, probes, recovered };
}

await fs.mkdir(folder, { recursive: true });
if (mode === "build") {
  const receipts = [];
  for (const [index, item] of payload.entries()) {
    const inputPath = path.join(folder, "inputs", item.id + ".xlsx");
    const answerPath = path.join(folder, "answers", item.id + ".xlsx");
    const workbook = author(item);
    workbook.recalculate();
    await (await SpreadsheetFile.exportXlsx(workbook)).save(inputPath);
    edit(workbook, item.edit);
    workbook.recalculate();
    await (await SpreadsheetFile.exportXlsx(workbook)).save(answerPath);
    const input = await inspectSaved(inputPath, { ...item, probes: [] });
    const answer = await inspectSaved(answerPath, item);
    if (item.preview) {
      for (const { name } of item.sheets) {
        const image = await workbook.render({ sheetName: name, range: "A1:K16", scale: 1, format: "png" });
        await fs.writeFile(path.join(folder, "preview-" + item.id + "-" + name + ".png"), new Uint8Array(await image.arrayBuffer()));
      }
    }
    receipts.push({ id: item.id, input, answer });
    if ((index + 1) % 10 === 0) console.log("Verified engine values for", index + 1, "workbook pairs");
  }
  await fs.writeFile(path.join(work, "engine.json"), JSON.stringify(receipts));
} else if (mode === "apply") {
  const book = await SpreadsheetFile.importXlsx(await FileBlob.load(payload.filename));
  edit(book, payload.edit);
  book.recalculate();
  await (await SpreadsheetFile.exportXlsx(book)).save(payload.output);
} else if (mode === "verify") {
  const receipt = await inspectSaved(payload.filename, payload.item);
  await fs.writeFile(path.join(folder, "candidate-engine.json"), JSON.stringify(receipt));
} else {
  throw new Error("Expected build, apply or verify");
}
