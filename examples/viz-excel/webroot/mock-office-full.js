/* 完整 mock：用于端到端验证「任务窗格已打开时 Ribbon 交互图命令链路」+ P19 可编辑性（数据区/替换）
   P19 增强：内存数据模型（__vizDB.cells / shapes），支持 getUsedRange columnCount、getCell、
   getResizedRange、getRangeByIndexes、getRange、shapes items/name/delete，可跑通
   「插入→写数据区→改数据→updateChartFromDataArea→替换」全链路。 */
window.Office = {
  HostType: { Excel: 1 },
  AsyncResultStatus: { Succeeded: 1 },
  onReady: function (cb) { cb({ host: 1 }); },
  context: {
    document: {
      settings: {
        _s: { pendingChartType: "", vizTheme: "ggplot2" },
        get: function (k) { return (k in this._s) ? this._s[k] : null; },
        set: function (k, v) { this._s[k] = v; },
        setAsync: function (k, v, cb) { this._s[k] = v; if (cb) cb({ status: 1 }); }
      }
    },
    ui: {
      displayDialogAsync: function (url, opts, cb) { if (cb) cb({ status: window.Office.AsyncResultStatus.Succeeded }); }
    }
  }
};
window.__insertedCount = 0; // 记录 shapes.addImage 调用次数（供自动插入断言）
window.__vizDB = { cells: [], shapes: [] }; // 内存工作簿：cells[r][c]，shapes 为图片数组
(function () {
  function _getCell(r, c) { return (window.__vizDB.cells[r] && window.__vizDB.cells[r][c] !== undefined) ? window.__vizDB.cells[r][c] : null; }
  function _setCell(r, c, v) { if (!window.__vizDB.cells[r]) window.__vizDB.cells[r] = []; window.__vizDB.cells[r][c] = v; }
  function _colCount() { let m = 0; window.__vizDB.cells.forEach(row => { if (row) m = Math.max(m, row.length); }); return m; }
  function _colName(i) { let s = ""; i++; while (i > 0) { const rem = (i - 1) % 26; s = String.fromCharCode(65 + rem) + s; i = Math.floor((i - 1) / 26); } return s; }
  function _addr(r0, c0, r1, c1) { return "Sheet1!" + _colName(c0) + (r0 + 1) + ":" + _colName(c1) + (r1 + 1); }
  function _rc(addr) { const m = /([A-Z]+)(\d+):([A-Z]+)(\d+)/.exec(addr.replace(/^.*!/, "")); if (!m) return { r0: 0, c0: 0, r1: 0, c1: 0 }; const col = s => { let n = 0; for (const ch of s) n = n * 26 + (ch.charCodeAt(0) - 64); return n - 1; }; return { r0: parseInt(m[2], 10) - 1, c0: col(m[1]), r1: parseInt(m[4], 10) - 1, c1: col(m[3]) }; }
  function _selected() {
    // 默认选区：与旧 mock 一致的 5 列样例数据（类别 + 4 组数值），供渲染链路使用
    return [["类别", "A", "B", "C", "D", "E"], ["组1", 1, 2, 3, 4, 5], ["组2", 3, 4, 5, 6, 7], ["组3", 5, 6, 7, 8, 9], ["组4", 7, 8, 9, 10, 11]];
  }
  window.__vizGetSelected = _selected;
  window.Excel = {
    run: async function (fn) {
      const ws = {
        shapes: {
          load: function () {},
          get items() { return window.__vizDB.shapes; },
          addImage: function (b64, opts) {
            const img = { type: "Picture", name: "", left: (opts && opts.left) || 20, top: (opts && opts.top) || 20, width: (opts && opts.width) || 520, height: (opts && opts.height) || 330, delete: function () { const i = window.__vizDB.shapes.indexOf(this); if (i >= 0) window.__vizDB.shapes.splice(i, 1); } };
            window.__vizDB.shapes.push(img);
            window.__insertedCount++;
            return img;
          }
        },
        getCell: function (r, c) {
          return { getResizedRange: function (dr, dc) { return { set values(m) { for (let i = 0; i < m.length; i++) for (let j = 0; j < m[i].length; j++) _setCell(r + i, c + j, m[i][j]); } }; } };
        },
        getRangeByIndexes: function (r0, c0, rows, cols) { return { load: function () {}, get address() { return _addr(r0, c0, r0 + rows - 1, c0 + cols - 1); } }; },
        getRange: function (addr) { const rc = _rc(addr); return { load: function () {}, get values() { const v = []; for (let r = rc.r0; r <= rc.r1; r++) { const row = []; for (let c = rc.c0; c <= rc.c1; c++) row.push(_getCell(r, c)); v.push(row); } return v; } }; }
      };
      const range = { values: _selected(), address: "Sheet1!A1:E5", load: function () {} };
      const ctx = {
        workbook: {
          getSelectedRange: function () { return range; },
          getUsedRange: function () { return { load: function () {}, get columnCount() { return Math.max(_colCount(), 1); }, get rowCount() { return window.__vizDB.cells.length || 1; } }; },
          worksheets: {
            getActiveWorksheet: function () { return ws; },
            add: function (name) {
              const nws = {
                name: name, range: null,
                getRangeByIndexes: function (r0, c0, rows, cols) { return { load: function () {}, set values(m) { for (let i = 0; i < m.length; i++) for (let j = 0; j < m[i].length; j++) _setCell(r0 + i, c0 + j, m[i][j]); }, get address() { return name + "!" + _addr(0, 0, rows - 1, cols - 1).split("!")[1]; } }; }
              };
              window.__vizDB.worksheets = window.__vizDB.worksheets || [];
              window.__vizDB.worksheets.push(nws);
              return nws;
            }
          }
        },
        sync: async function () {}
      };
      return await fn(ctx);
    }
  };
})();
