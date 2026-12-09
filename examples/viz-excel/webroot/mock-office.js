/* 仅用于布局验证测试页（test-layout.html），不在生产引用 */
window.Office = {
  HostType: { Excel: 1 },
  onReady: function (cb) { cb({ host: 1 }); },
  context: {
    document: {
      settings: {
        get: function (k) { return null; },
        set: function (k, v) {}
      }
    }
  }
};
