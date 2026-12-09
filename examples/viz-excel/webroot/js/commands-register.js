/* VizExcel 前端模块 - 命令注册：Office.actions.associate（P19 模块化拆分，按序加载）*/

// ---------------- 注册命令（Office.actions.associate） ----------------
Office.onReady(() => {
  Office.actions.associate("transformData", transformData);
  Office.actions.associate("dashboardCmd", dashboardCmd);
  Office.actions.associate("exportHtmlCmd", exportHtmlCmd);
  Office.actions.associate("clearCharts", clearCharts);
  // P23 问题C：⑧ 交互增强 / ⑨ 示例数据 面板入口
  Office.actions.associate("openInteract", openInteract);
  Office.actions.associate("openSamples", openSamples);
  // P18 辅助命令（对标 EasyShu Excel图表辅助功能）
  Office.actions.associate("alignChart", alignChart);
  Office.actions.associate("chartSize", chartSize);
  Office.actions.associate("refreshChart", refreshChart);
  Office.actions.associate("colorPicker", colorPicker);
  // P19 可编辑性命令（数据通道：用数据区更新；样式通道：打开面板）
  Office.actions.associate("updateChartFromDataArea", updateChartFromDataArea);
  Office.actions.associate("applyStyleToLastChart", applyStyleToLastChart);
});
// ---------------- 注册命令（Office.actions.associate） ----------------
Office.onReady(() => {
  Office.actions.associate("readSelection", readSelection);

  Office.actions.associate("chart_bar", (e) => renderStatic("bar", e));
  Office.actions.associate("chart_barh", (e) => renderStatic("barh", e));
  Office.actions.associate("chart_line", (e) => renderStatic("line", e));
  Office.actions.associate("chart_area", (e) => renderStatic("area", e));
  Office.actions.associate("chart_waterfall", (e) => renderStatic("waterfall", e));
  Office.actions.associate("chart_funnel", (e) => renderStatic("funnel", e));
  Office.actions.associate("chart_pie", (e) => renderStatic("pie", e));
  Office.actions.associate("chart_donut", (e) => renderStatic("donut", e));
  Office.actions.associate("chart_treemap", (e) => renderStatic("treemap", e));
  Office.actions.associate("chart_scatter", (e) => renderStatic("scatter", e));
  Office.actions.associate("chart_bubble", (e) => renderStatic("bubble", e));
  Office.actions.associate("chart_box", (e) => renderStatic("box", e));
  Office.actions.associate("chart_hist", (e) => renderStatic("hist", e));
  Office.actions.associate("chart_heatmap", (e) => renderStatic("heatmap", e));
  Office.actions.associate("chart_corr", (e) => renderStatic("corr", e));
  Office.actions.associate("chart_corr_signif", (e) => renderStatic("corr_signif", e));
  Office.actions.associate("chart_corr_ci", (e) => renderStatic("corr_ci", e));
  Office.actions.associate("chart_mantel_test", (e) => renderStatic("mantel_test", e));
  Office.actions.associate("chart_small_multiples", (e) => renderStatic("small_multiples", e));
  Office.actions.associate("chart_combo", (e) => renderStatic("combo", e));
  Office.actions.associate("chart_radar", (e) => renderStatic("radar", e));
  Office.actions.associate("chart_gantt", (e) => renderStatic("gantt", e));
  Office.actions.associate("chart_bullet", (e) => renderStatic("bullet", e));
  Office.actions.associate("chart_bar3d", (e) => renderStatic("bar3d", e));
  Office.actions.associate("chart_diverging", (e) => renderStatic("diverging", e));
  Office.actions.associate("chart_percent_stack", (e) => renderStatic("percent_stack", e));
  Office.actions.associate("chart_percent_stack_area", (e) => renderStatic("percent_stack_area", e));
  Office.actions.associate("chart_butterfly", (e) => renderStatic("butterfly", e));
  Office.actions.associate("chart_stack_bar", (e) => renderStatic("stack_bar", e));
  Office.actions.associate("chart_stack_area", (e) => renderStatic("stack_area", e));
  Office.actions.associate("chart_pyramid", (e) => renderStatic("pyramid", e));
  Office.actions.associate("chart_slope", (e) => renderStatic("slope", e));
  Office.actions.associate("chart_waffle", (e) => renderStatic("waffle", e));
  Office.actions.associate("chart_wordcloud", (e) => renderStatic("wordcloud", e));
  Office.actions.associate("chart_venn", (e) => renderStatic("venn", e));
  Office.actions.associate("chart_mosaic", (e) => renderStatic("mosaic", e));
  Office.actions.associate("chart_pareto", (e) => renderStatic("pareto", e));
  Office.actions.associate("chart_errorbar", (e) => renderStatic("errorbar", e));
  Office.actions.associate("chart_density", (e) => renderStatic("density", e));
  Office.actions.associate("chart_violin", (e) => renderStatic("violin", e));
  Office.actions.associate("chart_density2d", (e) => renderStatic("density2d", e));
  Office.actions.associate("chart_bcg", (e) => renderStatic("bcg", e));
  Office.actions.associate("chart_beeswarm", (e) => renderStatic("beeswarm", e));
  Office.actions.associate("chart_scatter3d", (e) => renderStatic("scatter3d", e));
  Office.actions.associate("chart_surface", (e) => renderStatic("surface", e));
  Office.actions.associate("chart_stream", (e) => renderStatic("stream", e));
  Office.actions.associate("chart_pca", (e) => renderStatic("pca", e));
  Office.actions.associate("chart_kmeans", (e) => renderStatic("kmeans", e));
  Office.actions.associate("chart_dendrogram", (e) => renderStatic("dendrogram", e));
  Office.actions.associate("chart_elbow", (e) => renderStatic("elbow", e));
  Office.actions.associate("chart_silhouette", (e) => renderStatic("silhouette", e));
  Office.actions.associate("chart_gmm", (e) => renderStatic("gmm", e));
  Office.actions.associate("chart_pam", (e) => renderStatic("pam", e));
  Office.actions.associate("chart_echarts_corr", (e) => openInteractive("echarts_corr", e));
  Office.actions.associate("chart_echarts_corr_stats", (e) => openInteractive("echarts_corr_stats", e));
  Office.actions.associate("chart_kpi_card", (e) => renderStatic("kpi_card", e));
  Office.actions.associate("chart_kpi_cards", (e) => renderStatic("kpi_cards", e));
  Office.actions.associate("chart_gauge_mpl", (e) => renderStatic("gauge_mpl", e));

  Office.actions.associate("chart_echarts_bar", (e) => openInteractive("echarts_bar", e));
  Office.actions.associate("chart_echarts_line", (e) => openInteractive("echarts_line", e));
  Office.actions.associate("chart_echarts_pie", (e) => openInteractive("echarts_pie", e));
  Office.actions.associate("chart_echarts_radar", (e) => openInteractive("echarts_radar", e));
  Office.actions.associate("chart_echarts_gauge", (e) => openInteractive("echarts_gauge", e));
  Office.actions.associate("chart_echarts_sankey", (e) => openInteractive("echarts_sankey", e));
  Office.actions.associate("chart_echarts_map", (e) => openInteractive("echarts_map", e));
  Office.actions.associate("chart_echarts_rose", (e) => openInteractive("echarts_rose", e));
  Office.actions.associate("chart_echarts_graph", (e) => openInteractive("echarts_graph", e));
  Office.actions.associate("chart_echarts_combo", (e) => openInteractive("echarts_combo", e));
  Office.actions.associate("chart_echarts_scatter", (e) => openInteractive("echarts_scatter", e));
  Office.actions.associate("chart_echarts_treemap", (e) => openInteractive("echarts_treemap", e));
  Office.actions.associate("chart_echarts_candlestick", (e) => openInteractive("echarts_candlestick", e));
  Office.actions.associate("chart_echarts_calendar", (e) => openInteractive("echarts_calendar", e));
  Office.actions.associate("chart_echarts_sunburst", (e) => openInteractive("echarts_sunburst", e));
  Office.actions.associate("chart_echarts_map_bubble", (e) => openInteractive("echarts_map_bubble", e));
  Office.actions.associate("chart_echarts_map_heat", (e) => openInteractive("echarts_map_heat", e));
  Office.actions.associate("chart_echarts_funnel", (e) => openInteractive("echarts_funnel", e));
  Office.actions.associate("chart_echarts_boxplot", (e) => openInteractive("echarts_boxplot", e));
  // ---------- 统计检验与质量分析（EasyShu R 目录） ----------
  Office.actions.associate("chart_qq_plot", (e) => renderStatic("qq_plot", e));
  Office.actions.associate("chart_pp_plot", (e) => renderStatic("pp_plot", e));
  Office.actions.associate("chart_ecdf", (e) => renderStatic("ecdf", e));
  Office.actions.associate("chart_prob_dist", (e) => renderStatic("prob_dist", e));
  Office.actions.associate("chart_run_chart", (e) => renderStatic("run_chart", e));
  Office.actions.associate("chart_xmr_chart", (e) => renderStatic("xmr_chart", e));
  Office.actions.associate("chart_xbar_r_chart", (e) => renderStatic("xbar_r_chart", e));
  Office.actions.associate("chart_capability", (e) => renderStatic("capability", e));
  Office.actions.associate("chart_ridgeline", (e) => renderStatic("ridgeline", e));
  Office.actions.associate("chart_lollipop", (e) => renderStatic("lollipop", e));
  Office.actions.associate("chart_parallel_coords", (e) => renderStatic("parallel_coords", e));
  Office.actions.associate("chart_dumbbell", (e) => renderStatic("dumbbell", e));
  Office.actions.associate("chart_lorenz", (e) => renderStatic("lorenz", e));
  Office.actions.associate("chart_marginal_scatter", (e) => renderStatic("marginal_scatter", e));
  Office.actions.associate("chart_hexbin", (e) => renderStatic("hexbin", e));
  Office.actions.associate("chart_contour_density", (e) => renderStatic("contour_density", e));
  Office.actions.associate("chart_roc_curve", (e) => renderStatic("roc_curve", e));
  Office.actions.associate("chart_forest_plot", (e) => renderStatic("forest_plot", e));

  Office.actions.associate("chart_echarts_heatmap", (e) => openInteractive("echarts_heatmap", e));
  Office.actions.associate("chart_milestone", (e) => openInteractive("milestone", e));
  Office.actions.associate("chart_fcm", (e) => renderStatic("fcm", e));
  Office.actions.associate("chart_gap_stat", (e) => renderStatic("gap_stat", e));
  Office.actions.associate("chart_splom", (e) => renderStatic("splom", e));
  Office.actions.associate("chart_echarts_chord", (e) => openInteractive("echarts_chord", e));
  Office.actions.associate("chart_echarts_circle_treemap", (e) => openInteractive("echarts_circle_treemap", e));
  Office.actions.associate("chart_pca_biplot", (e) => renderStatic("pca_biplot", e));
  Office.actions.associate("chart_tsne", (e) => renderStatic("tsne", e));
  Office.actions.associate("chart_bic_aic", (e) => renderStatic("bic_aic", e));
  Office.actions.associate("chart_dbscan", (e) => renderStatic("dbscan", e));
  Office.actions.associate("chart_mean_shift", (e) => renderStatic("mean_shift", e));
  Office.actions.associate("chart_themeriver", (e) => openInteractive("themeriver", e));
  Office.actions.associate("chart_echarts_truncated", (e) => openInteractive("echarts_truncated", e));
  Office.actions.associate("chart_echarts_truncated_barh", (e) => openInteractive("echarts_truncated_barh", e));
  Office.actions.associate("chart_echarts_stack_guide", (e) => openInteractive("echarts_stack_guide", e));

  Office.actions.associate("exportPng", exportPng);
  Office.actions.associate("insertExcel", insertExcel);

  Office.actions.associate("setTheme_ggplot2", (e) => setThemeCommand("ggplot2", e));
  Office.actions.associate("setTheme_Set1", (e) => setThemeCommand("Set1", e));
  Office.actions.associate("setTheme_Set2", (e) => setThemeCommand("Set2", e));
  Office.actions.associate("setTheme_Set3", (e) => setThemeCommand("Set3", e));
  Office.actions.associate("setTheme_Paired", (e) => setThemeCommand("Paired", e));
  Office.actions.associate("setTheme_Dark2", (e) => setThemeCommand("Dark2", e));
  Office.actions.associate("setTheme_Accent", (e) => setThemeCommand("Accent", e));
  Office.actions.associate("setTheme_bz1", (e) => setThemeCommand("商业周刊1", e));
  Office.actions.associate("setTheme_bz2", (e) => setThemeCommand("商业周刊2", e));
  Office.actions.associate("setTheme_hj1", (e) => setThemeCommand("华尔街日报1", e));
  Office.actions.associate("setTheme_hj2", (e) => setThemeCommand("华尔街日报2", e));
  Office.actions.associate("setTheme_hj3", (e) => setThemeCommand("华尔街日报3", e));
  Office.actions.associate("setTheme_jjxr1", (e) => setThemeCommand("经济学人1", e));
  Office.actions.associate("setTheme_jjxr2", (e) => setThemeCommand("经济学人2", e));
});
