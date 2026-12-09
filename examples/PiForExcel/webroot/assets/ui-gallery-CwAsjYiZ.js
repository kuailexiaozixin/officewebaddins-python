import"./register-components-QWe-Glta.js";import{n as e,r as t}from"./html-D1A6wMKX.js";var n=document.getElementById(`gallery-root`);if(!n)throw Error(`Missing #gallery-root`);var r=n;r.style.cssText=`
  max-width: 380px;
  margin: 0 auto;
  padding: 16px;
  font-family: var(--font-sans);
  background: var(--background);
  color: var(--foreground);
  min-height: 100vh;
`;function i(e,t){let n=document.createElement(`div`);n.setAttribute(`data-gallery`,e),n.style.cssText=`margin-bottom: 32px;`;let i=document.createElement(`h3`);return i.textContent=t,i.style.cssText=`
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: var(--muted-foreground);
    margin: 0 0 12px;
    padding-bottom: 6px;
    border-bottom: 1px solid var(--alpha-8);
  `,n.appendChild(i),r.appendChild(n),n}var a=i(`badges`,`Overlay Badges`),o=document.createElement(`div`);o.style.cssText=`display: flex; gap: 8px; flex-wrap: wrap;`;for(let e of[`muted`,`ok`,`warn`,`info`]){let t=document.createElement(`span`);t.className=`pi-overlay-badge pi-overlay-badge--${e}`,t.textContent=e===`muted`?`Read only`:e===`ok`?`Connected`:e===`warn`?`Warning`:`Info`,o.appendChild(t)}a.appendChild(o);var s=i(`file-items`,`File List Items`);function c(e,t,n){let r=document.createElement(`button`);r.type=`button`,r.className=`pi-files-item pi-files-item--muted`,r.style.cssText=`width: 100%;`;let i=document.createElement(`span`);i.className=`pi-files-item__icon`,i.textContent=`📄`;let a=document.createElement(`div`);a.className=`pi-files-item__info`;let o=document.createElement(`div`);o.className=`pi-files-item__name-row`;let s=document.createElement(`span`);s.className=`pi-files-item__name`,s.textContent=e,o.appendChild(s);let c=document.createElement(`span`);if(c.className=`pi-files-item__meta`,c.textContent=t,a.append(o,c),r.append(i,a),n){let e=document.createElement(`span`);e.className=`pi-overlay-badge pi-overlay-badge--muted`,e.textContent=n,r.appendChild(e)}let l=document.createElement(`span`);return l.className=`pi-files-item__arrow`,l.textContent=`›`,r.appendChild(l),r}s.appendChild(c(`cache-observability-baselines.md`,`Pi documentation · 2.98 KB`,`Read only`)),s.appendChild(c(`context-management-policy.md`,`Pi documentation · 12.0 KB`,`Read only`)),s.appendChild(c(`quarterly-report.xlsx`,`1.2 MB · Uploaded · 2h ago`));var l=i(`tool-cards`,`Tool Cards`);function u(n,r,i){let a=document.createElement(`div`);a.className=`pi-tool-card`,a.setAttribute(`data-state`,n),a.setAttribute(`data-tool-name`,`fill_formula`);let o=document.createElement(`div`);o.className=`pi-tool-card__header`;let s=document.createElement(`div`);s.className=`pi-tool-card__toggle pi-tool-card__toggle--static`;let c=document.createElement(`span`);c.className=`pi-tool-card__toggle-main`;let l=document.createElement(`span`);return l.className=`pi-tool-card__title`,t(l,`<strong>${e(r)}</strong> <span class="pi-tool-card__detail-text">${e(i)}</span>`,`UI gallery mock tool-card markup with escaped demo labels`),c.appendChild(l),s.appendChild(c),o.appendChild(s),a.appendChild(o),a}l.appendChild(u(`complete`,`Filled`,`'Cash Flow'!D10:L10 — 9 changes`)),l.appendChild(u(`complete`,`Filled`,`'Cash Flow'!D13:L13 — 9 changes`)),l.appendChild(u(`complete`,`Filled`,`'Cash Flow'!D14:L14 — 9 changes`)),l.appendChild(u(`error`,`Fill`,`'Cash Flow'!D15:L15 — error`));var d=i(`tool-groups`,`Grouped Tool Cards`),f=document.createElement(`div`);f.className=`pi-tool-group`;var p=document.createElement(`button`);p.type=`button`,p.className=`pi-tool-group__header`,p.setAttribute(`aria-expanded`,`true`);var m=document.createElement(`span`);m.className=`pi-tool-group__chevron`,m.textContent=`▸`;var h=document.createElement(`span`);h.className=`pi-tool-group__label`,h.textContent=`5 fill operations`,p.append(m,h),p.addEventListener(`click`,()=>{let e=f.classList.toggle(`pi-tool-group--collapsed`);p.setAttribute(`aria-expanded`,e?`false`:`true`);for(let t of f.children)t!==p&&(t instanceof HTMLElement?t:null)?.style.setProperty(`display`,e?`none`:``)}),f.appendChild(p);for(let e=10;e<=14;e++){let t=document.createElement(`div`),n=u(`complete`,`Filled`,`'Cash Flow'!D${e}:L${e} — 9 changes`);t.appendChild(n),f.appendChild(t)}d.appendChild(f);var g=i(`diff-table`,`Cell Changes Diff Table`),_=document.createElement(`div`);_.className=`pi-tool-card__section`,t(_,`
  <div class="pi-tool-card__section-label">Changes (9)</div>
  <div class="pi-tool-card__diff">
    <table class="pi-tool-card__diff-table">
      <thead>
        <tr><th>Cell</th><th>Before</th><th>After</th></tr>
      </thead>
      <tbody>
        <tr>
          <td class="pi-tool-card__diff-cell"><span class="pi-cell-ref">D10</span></td>
          <td>
            <div class="pi-tool-card__diff-value">$125,000</div>
            <div class="pi-tool-card__diff-formula">ƒ =C19+C24</div>
          </td>
          <td>
            <div class="pi-tool-card__diff-value">$130,000</div>
            <div class="pi-tool-card__diff-formula">ƒ =D19+D24</div>
          </td>
        </tr>
        <tr>
          <td class="pi-tool-card__diff-cell"><span class="pi-cell-ref">E10</span></td>
          <td>
            <div class="pi-tool-card__diff-value">$130,000</div>
            <div class="pi-tool-card__diff-formula">ƒ =D19+D24</div>
          </td>
          <td>
            <div class="pi-tool-card__diff-value">$135,000</div>
            <div class="pi-tool-card__diff-formula">ƒ =E19+E24</div>
          </td>
        </tr>
        <tr>
          <td class="pi-tool-card__diff-cell"><span class="pi-cell-ref">F10</span></td>
          <td>
            <div class="pi-tool-card__diff-value">$135,000</div>
            <div class="pi-tool-card__diff-formula">ƒ =E19+E24</div>
          </td>
          <td>
            <div class="pi-tool-card__diff-value">$140,000</div>
            <div class="pi-tool-card__diff-formula">ƒ =F19+F24</div>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
`,`static UI gallery diff-table fixture markup`),g.appendChild(_);var v=i(`text-preview`,`File Text Preview`),y=`# Context Management Policy

**Status:** Active policy (2026-02-12)
**Scope:** How Pi for Excel builds and manages context

## Why this exists

We optimize for **answer quality and reliability** across multi-turn sessions. In practice, quality drops when we blindly stuff context or let it grow unbounded.

## Core principles

1. **Minimal viable context** — include only what improves this turn.
2. **Freshness over volume** — recent state > historical state.
3. **Bounded growth** — auto-compact before hitting limits.`,b=document.createElement(`div`);b.style.cssText=`font-size: 10px; color: var(--muted-foreground); margin: 0 0 4px; opacity: 0.8;`,b.textContent=`Markdown file — rendered`,v.appendChild(b);var x=document.createElement(`div`);x.className=`pi-files-detail-preview pi-files-detail-preview--markdown`;var S=document.createElement(`markdown-block`);S.content=y,x.appendChild(S);var C=document.createElement(`div`);C.className=`pi-files-detail-preview__fade`,x.appendChild(C),v.appendChild(x);var w=document.createElement(`div`);w.style.cssText=`font-size: 10px; color: var(--muted-foreground); margin: 12px 0 4px; opacity: 0.8;`,w.textContent=`Plain text file — wrapped, no line numbers`,v.appendChild(w);var T=document.createElement(`div`);T.className=`pi-files-detail-preview pi-files-detail-preview--text`;var E=document.createElement(`div`);E.className=`pi-files-detail-preview__body`,E.textContent=`region,quarter,revenue,cost,margin
EMEA,Q1 2026,1204000,861000,0.285
EMEA,Q2 2026,1287500,903200,0.298
APAC,Q1 2026,644800,517900,0.197
APAC,Q2 2026,701300,548100,0.218`,T.appendChild(E),v.appendChild(T);var D=i(`buttons`,`Overlay Buttons`),O=document.createElement(`div`);O.className=`pi-files-detail-actions`;for(let[e,t]of[[`Open ↗`,`pi-overlay-btn pi-overlay-btn--ghost pi-overlay-btn--compact`],[`Download`,`pi-overlay-btn pi-overlay-btn--ghost pi-overlay-btn--compact`],[`Delete`,`pi-overlay-btn pi-overlay-btn--danger pi-overlay-btn--compact`]]){let n=document.createElement(`button`);n.type=`button`,n.className=t,n.textContent=e,O.appendChild(n)}D.appendChild(O);var k=i(`toasts`,`Toast Notifications`);for(let[e,t]of[[`Closed Chat 3`,`pi-toast visible pi-toast--action`],[`Tab name reset`,`pi-toast visible`],[`Could not save`,`pi-toast visible pi-toast--error`]]){let n=document.createElement(`div`);n.className=t,n.style.cssText=`position: relative; top: 0; left: 0; transform: none; opacity: 1; pointer-events: auto; margin-bottom: 8px;`;let r=document.createElement(`div`);r.className=`pi-toast__content`;let i=document.createElement(`span`);if(i.className=`pi-toast__message`,i.textContent=e,r.appendChild(i),t.includes(`pi-toast--action`)){let e=document.createElement(`button`);e.type=`button`,e.className=`pi-toast__action`,e.textContent=`Undo`,r.appendChild(e)}n.appendChild(r),k.appendChild(n)}var A=i(`markdown`,`Markdown Rendering (font consistency)`),j=document.createElement(`markdown-block`);j.content=`The formula is \`=IF(C$4-Assumptions!$B$10+1=Assumptions!$B$49,...)\` — C4 = calendaryear (2025 for Year 1, 2031 for Year 7).

Assumptions!B10 = 2025 (start year) − Assumptions!B$49 = 7

So for Year 7 (column I, calendar year 2031): 2031 – 2025 + 1 = 7 ✓`,A.appendChild(j);var M=i(`activity-block`,`Activity Block (Phase 2 proposal)`),N=document.createElement(`style`);N.textContent=`
  /* Proposal: pi-activity — condensed tool-run block (mockup only) */
  .pi-activity {
    border: var(--pill-green-border);
    background: var(--pill-green-bg);
    border-radius: var(--pill-radius);
    box-shadow: var(--pill-shadow);
    overflow: hidden;
    margin-bottom: 12px;
  }
  .pi-activity--working {
    border: var(--pill-border);
    background: var(--pill-bg);
  }
  .pi-activity__header {
    display: flex;
    align-items: center;
    gap: 8px;
    width: 100%;
    padding: var(--pill-padding-y) var(--pill-padding-x);
    border: none;
    background: none;
    cursor: pointer;
    font-family: var(--font-sans);
    font-size: var(--text-base);
    color: var(--muted-foreground);
    text-align: left;
    transition: color var(--duration-fast);
  }
  .pi-activity__header:hover { color: var(--foreground); }
  .pi-activity__chevron {
    font-size: var(--text-sm);
    opacity: 0.55;
    flex-shrink: 0;
    width: 12px;
    transition: transform var(--duration-fast);
  }
  .pi-activity__header:hover .pi-activity__chevron { opacity: 1; }
  .pi-activity--open .pi-activity__chevron { transform: rotate(90deg); }
  .pi-activity__summary {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    min-width: 0;
  }
  .pi-activity__count {
    margin-left: auto;
    flex-shrink: 0;
    font-size: var(--text-sm);
    opacity: 0.7;
  }
  .pi-activity__count em {
    font-style: normal;
    color: var(--destructive);
  }
  .pi-activity__steps {
    border-top: 1px solid var(--green-alpha-12);
    padding: 4px 0 6px;
  }
  .pi-activity__step {
    display: flex;
    align-items: center;
    gap: 8px;
    width: 100%;
    padding: 3px var(--pill-padding-x);
    border: none;
    background: none;
    cursor: pointer;
    text-align: left;
    font-family: var(--font-sans);
    font-size: var(--text-sm);
    color: var(--muted-foreground);
  }
  .pi-activity__step:hover { color: var(--foreground); }
  .pi-activity__step-status {
    flex-shrink: 0;
    width: 12px;
    font-size: var(--text-xs);
    color: var(--pi-green);
    opacity: 0.8;
  }
  .pi-activity__step-status--error { color: var(--destructive); }
  .pi-activity__step-label {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    min-width: 0;
  }
  .pi-activity__step-label strong { font-weight: 400; }
  .pi-activity__step-detail { opacity: 0.7; }
  .pi-activity__step--error .pi-activity__step-label { color: var(--destructive); }
  .pi-activity__drilldown {
    padding: 2px var(--pill-padding-x) 8px calc(var(--pill-padding-x) + 20px);
  }
`,M.appendChild(N);var P=document.createElement(`p`);P.style.cssText=`font-size: 11px; color: var(--muted-foreground); margin: 0 0 12px;`,P.textContent=`Proposal: one block per tool run instead of one card per call. States: live (working), collapsed (default when done), expanded with drill-in.`,M.appendChild(P);var F=[{verb:`Read`,detail:`'Cash Flow'!A1:N40`},{verb:`Filled`,detail:`'Cash Flow'!D10:L10 — 9 changes`},{verb:`Filled`,detail:`'Cash Flow'!D13:L13 — 9 changes`},{verb:`Fill`,detail:`'Cash Flow'!D15:L15 — #REF! error`,error:!0},{verb:`Formatted`,detail:`'Cash Flow'!D10:L15 — currency`}];function I(n){let r=document.createElement(`div`);r.className=n===`working`?`pi-activity pi-activity--working`:n===`open`?`pi-activity pi-activity--open`:`pi-activity`;let i=document.createElement(`button`);if(i.type=`button`,i.className=`pi-activity__header`,n===`working`){let e=document.createElement(`span`);e.className=`pi-thinking-label--streaming pi-activity__summary`,e.textContent=`Working — formatting 'Cash Flow'!D10:L15`;let t=document.createElement(`span`);t.className=`pi-activity__count`,t.textContent=`step 5`,i.append(e,t)}else{let e=document.createElement(`span`);e.className=`pi-activity__chevron`,e.textContent=`▸`;let n=document.createElement(`span`);n.className=`pi-activity__summary`,n.textContent=`Worked for 8s`;let r=document.createElement(`span`);r.className=`pi-activity__count`,t(r,`5 steps · <em>1 issue</em>`,`UI gallery mock activity count with static demo markup`),i.append(e,n,r)}if(r.appendChild(i),n===`open`){let n=document.createElement(`div`);n.className=`pi-activity__steps`,F.forEach((r,i)=>{let a=document.createElement(`button`);a.type=`button`,a.className=r.error?`pi-activity__step pi-activity__step--error`:`pi-activity__step`;let o=document.createElement(`span`);o.className=r.error?`pi-activity__step-status pi-activity__step-status--error`:`pi-activity__step-status`,o.textContent=r.error?`✕`:`✓`;let s=document.createElement(`span`);if(s.className=`pi-activity__step-label`,t(s,`<strong>${e(r.verb)}</strong> <span class="pi-activity__step-detail">${e(r.detail)}</span>`,`UI gallery mock activity step with escaped demo labels`),a.append(o,s),n.appendChild(a),i===3){let e=document.createElement(`div`);e.className=`pi-activity__drilldown`,e.appendChild(u(`error`,`Fill`,`'Cash Flow'!D15:L15 — #REF! error`)),n.appendChild(e)}}),r.appendChild(n)}return r}for(let[e,t]of[[`Live (streaming)`,`working`],[`Done — collapsed (default)`,`collapsed`],[`Done — expanded with drill-in`,`open`]]){let n=document.createElement(`div`);n.style.cssText=`font-size: 10px; color: var(--muted-foreground); margin: 0 0 4px; opacity: 0.8;`,n.textContent=e,M.appendChild(n),M.appendChild(I(t))}console.log(`[ui-gallery] Rendered all sections`);