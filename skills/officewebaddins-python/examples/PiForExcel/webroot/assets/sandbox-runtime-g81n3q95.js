import{n as e}from"./rolldown-runtime-Dd_uD5pT.js";import{n as t,t as n}from"./type-Bl9pQxTB.js";import{_ as r,r as i}from"./overlay-ids-x-tcxvLT.js";import{n as a,r as o,t as s}from"./sandbox-ui-B8ef8rfR.js";var c=`pi-widget-slot`,l=`pi-widget-slot-below`,u=`pi-widget-slot`,d=72,f=640,p=new Map,ee=0;function m(e,t){return`${e}::${t}`}function h(e){return typeof e==`number`&&!Number.isNaN(e)&&Number.isFinite(e)}function g(e,t){return e===`above-input`||e===`below-input`?e:t?.placement??`above-input`}function te(e,t){return h(e)?e:t?.order??0}function ne(e){return Math.round(Math.max(d,Math.min(f,e)))}function _(e){if(e!==void 0){if(e===null)return null;if(h(e))return ne(e)}}function re(e,t){return e!==null&&t!==null&&t<e?{minHeightPx:e,maxHeightPx:e}:{minHeightPx:e,maxHeightPx:t}}function ie(e,t,n){let r=_(e),i=_(t);return re(r===void 0?n?.minHeightPx??null:r,i===void 0?n?.maxHeightPx??null:i)}function v(e,t,n){let r=typeof e==`boolean`?e:n?.collapsible??!1;return r?{collapsible:r,collapsed:typeof t==`boolean`?t:n?.collapsed??!1}:{collapsible:!1,collapsed:!1}}function ae(e,t){let n=e.ownerId.trim();if(n.length===0)throw Error(`Widget owner id cannot be empty.`);let r=e.id.trim();if(r.length===0)throw Error(`Widget id cannot be empty.`);let i=typeof e.title==`string`?e.title.trim():t?.title??``,a=g(e.placement,t),o=te(e.order,t),s=v(e.collapsible,e.collapsed,t?{collapsible:t.collapsible,collapsed:t.collapsed}:null),c=ie(e.minHeightPx,e.maxHeightPx,t?{minHeightPx:t.minHeightPx,maxHeightPx:t.maxHeightPx}:null);return{ownerId:n,id:r,element:e.element,title:i,placement:a,order:o,collapsible:s.collapsible,collapsed:s.collapsed,minHeightPx:c.minHeightPx,maxHeightPx:c.maxHeightPx,createdAt:t?.createdAt??ee++}}function oe(){let e=document.getElementById(c);if(e)return e;let t=document.querySelector(`.pi-input-area`);if(!t)return null;let n=t.parentElement;return n?(e=document.createElement(`div`),e.id=c,e.className=u,n.insertBefore(e,t),e):null}function se(){let e=document.getElementById(l);if(e)return e;let t=document.querySelector(`.pi-input-area`);if(!t)return null;let n=t.parentElement;return n?(e=document.createElement(`div`),e.id=l,e.className=u,n.insertBefore(e,t.nextSibling),e):null}function y(e){return[...e].sort((e,t)=>e.order===t.order?e.createdAt===t.createdAt?e.id.localeCompare(t.id):e.createdAt-t.createdAt:e.order-t.order)}function b(e){let t=document.createElement(`span`);return t.className=`pi-ext-widget-title`,t.textContent=e.title.length>0?e.title:e.id,t}function x(e){let t=document.createElement(`section`);if(t.className=`pi-overlay-surface pi-ext-widget-card`,t.dataset.widgetOwnerId=e.ownerId,t.dataset.widgetId=e.id,t.dataset.widgetPlacement=e.placement,e.title.length>0||e.collapsible){if(e.collapsible){let n=document.createElement(`button`);n.type=`button`,n.className=`pi-ext-widget-header pi-ext-widget-header--toggle`,n.setAttribute(`aria-expanded`,e.collapsed?`false`:`true`),n.setAttribute(`aria-label`,`${e.collapsed?`Expand`:`Collapse`} widget ${e.title.length>0?e.title:e.id}`);let r=b(e),i=document.createElement(`span`);i.className=`pi-ext-widget-header__state`;let a=document.createElement(`span`);a.className=`pi-ext-widget-header__icon`,a.textContent=e.collapsed?`▸`:`▾`;let o=document.createElement(`span`);o.className=`pi-ext-widget-header__action`,o.textContent=e.collapsed?`Expand`:`Collapse`,i.append(a,o),n.append(r,i),n.addEventListener(`click`,()=>{e.collapsed=!e.collapsed,C()}),t.appendChild(n)}else{let n=document.createElement(`div`);n.className=`pi-ext-widget-header`,n.appendChild(b(e)),t.appendChild(n)}}let n=document.createElement(`div`);return n.className=`pi-ext-widget-body`,e.minHeightPx!==null&&(n.style.minHeight=`${e.minHeightPx}px`),e.maxHeightPx!==null&&(n.style.maxHeight=`${e.maxHeightPx}px`,n.style.overflowY=`auto`,n.classList.add(`pi-ext-widget-body--scrollable`)),n.hidden=e.collapsed,e.collapsed&&t.classList.add(`is-collapsed`),n.replaceChildren(e.element),t.appendChild(n),t}function S(e,t){e&&(e.replaceChildren(...t.map(e=>x(e))),e.style.display=t.length>0?`flex`:`none`)}function C(){let e=Array.from(p.values()),t=y(e.filter(e=>e.placement===`above-input`)),n=y(e.filter(e=>e.placement===`below-input`));S(oe(),t),S(se(),n)}function w(e){let t=m(e.ownerId,e.id),n=ae(e,p.get(t)??null);p.set(t,n),C()}function T(e,t){let n=m(e.trim(),t.trim());p.delete(n)&&C()}function E(e){let t=e.trim();if(t.length===0)return;let n=!1;for(let e of p.keys())e.startsWith(`${t}::`)&&(p.delete(e),n=!0);n&&C()}function ce(e){return typeof e==`object`&&!!e&&!Array.isArray(e)}var D=`pi.extension.sandbox.rpc.v1`,O=15e3,k=`bootstrap`;function A(e){if(!ce(e))return!1;let t=e.channel,n=e.instanceId,r=e.direction,i=e.kind;return t!==`pi.extension.sandbox.rpc.v1`||typeof n!=`string`||r!==`sandbox_to_host`&&r!==`host_to_sandbox`?!1:typeof i==`string`}function j(e){if(!A(e))return!1;let t=e.kind;return t!==`request`&&t!==`response`&&t!==`event`?!1:t===`request`?typeof e.requestId==`string`&&typeof e.method==`string`:t===`response`?typeof e.requestId==`string`&&typeof e.ok==`boolean`:typeof e.event==`string`}function M(e){return JSON.stringify(e).replace(/</g,`\\u003c`)}function N(e){let t=e.source.kind===`inline`?{kind:`inline`,code:e.source.code}:{kind:`module`,specifier:e.source.specifier};return`<!doctype html>
<html>
  <head>
    <meta charset="utf-8" />
  </head>
  <body>
    <script type="module">
      const config = ${M({channel:D,bootstrapKind:k,instanceId:e.instanceId,extensionName:e.extensionName,source:t,widgetApiV2Enabled:e.widgetApiV2Enabled})};

      const pendingHostRequests = new Map();
      const commandHandlers = new Map();
      const toolHandlers = new Map();
      const agentEventHandlers = new Map();
      const uiActionHandlers = new Map();
      const overlayActionIds = new Set();
      const widgetActionIds = new Set();
      const widgetActionIdsByWidgetId = new Map();
      const LEGACY_WIDGET_ID = "__legacy__";
      const ALLOWED_UI_TAGS = new Set([
        "div",
        "span",
        "p",
        "strong",
        "em",
        "code",
        "pre",
        "ul",
        "ol",
        "li",
        "h1",
        "h2",
        "h3",
        "h4",
        "h5",
        "h6",
        "button",
      ]);

      let hostPort = null;
      let nextRequestId = 1;
      let moduleDeactivate = null;
      let cleanups = [];
      let activating = true;
      const activationOps = [];

      function getErrorMessage(error) {
        if (error instanceof Error && error.message.trim().length > 0) {
          return error.message;
        }
        return String(error);
      }

      function sendToHost(envelope) {
        if (!hostPort) {
          throw new Error('Sandbox host port is not ready');
        }

        hostPort.postMessage(envelope);
      }

      function sendEvent(eventName, data) {
        sendToHost({
          channel: config.channel,
          instanceId: config.instanceId,
          direction: "sandbox_to_host",
          kind: "event",
          event: eventName,
          data,
        });
      }

      function respondToHost(requestId, ok, payload) {
        const message = {
          channel: config.channel,
          instanceId: config.instanceId,
          direction: "sandbox_to_host",
          kind: "response",
          requestId,
          ok,
        };

        if (ok) {
          message.result = payload;
        } else {
          message.error = typeof payload === "string" ? payload : "Unknown sandbox error";
        }

        sendToHost(message);
      }

      function requestHost(method, params) {
        const requestId = 'host-' + String(nextRequestId++);

        return new Promise((resolve, reject) => {
          pendingHostRequests.set(requestId, { resolve, reject });

          sendToHost({
            channel: config.channel,
            instanceId: config.instanceId,
            direction: "sandbox_to_host",
            kind: "request",
            requestId,
            method,
            params,
          });
        });
      }

      function collectActivationCleanups(result) {
        if (typeof result === "undefined") {
          return [];
        }

        if (typeof result === "function") {
          return [result];
        }

        if (!Array.isArray(result)) {
          throw new Error("activate(api) must return void, a cleanup function, or an array of cleanup functions");
        }

        const list = [];
        for (const item of result) {
          if (typeof item !== "function") {
            throw new Error("activate(api) returned an invalid cleanup entry; expected a function");
          }

          list.push(item);
        }

        return list;
      }

      function clearSurfaceActions(surfaceActions) {
        for (const actionId of surfaceActions) {
          uiActionHandlers.delete(actionId);
        }

        surfaceActions.clear();
      }

      function clearWidgetActions(widgetId) {
        const actionIds = widgetActionIdsByWidgetId.get(widgetId);
        if (!actionIds) {
          return;
        }

        clearSurfaceActions(actionIds);
        widgetActionIdsByWidgetId.delete(widgetId);
      }

      function clearAllWidgetActions() {
        for (const widgetId of widgetActionIdsByWidgetId.keys()) {
          clearWidgetActions(widgetId);
        }
      }

      function getWidgetSurfaceActions(widgetId) {
        if (!config.widgetApiV2Enabled) {
          return widgetActionIds;
        }

        const existing = widgetActionIdsByWidgetId.get(widgetId);
        if (existing) {
          clearSurfaceActions(existing);
        }

        const next = new Set();
        widgetActionIdsByWidgetId.set(widgetId, next);
        return next;
      }

      function sanitizeActionToken(value) {
        if (typeof value !== "string") {
          return "";
        }

        const cleaned = value.trim().replace(/[^A-Za-z0-9:_-]/g, "");
        if (cleaned.length === 0) {
          return "";
        }

        return cleaned.slice(0, 48);
      }

      function registerUiAction(surface, sourceAction, element, surfaceActions) {
        const actionToken = sanitizeActionToken(sourceAction);
        if (!actionToken) {
          return null;
        }

        const baseActionId = surface + ":" + actionToken;
        let actionId = baseActionId;
        let suffix = 1;

        while (uiActionHandlers.has(actionId)) {
          actionId = baseActionId + "-" + String(suffix);
          suffix += 1;
        }

        uiActionHandlers.set(actionId, () => {
          const click = new MouseEvent("click", {
            bubbles: true,
            cancelable: true,
          });
          element.dispatchEvent(click);
        });

        surfaceActions.add(actionId);
        return actionId;
      }

      function normalizeUiTag(tagName) {
        const lowered = typeof tagName === "string"
          ? tagName.toLowerCase()
          : "div";

        if (!ALLOWED_UI_TAGS.has(lowered)) {
          return "div";
        }

        return lowered;
      }

      function projectUiNode(node, surface, surfaceActions, depth = 0) {
        if (!node || depth > 12) {
          return null;
        }

        if (node.nodeType === Node.TEXT_NODE) {
          const text = typeof node.textContent === "string" ? node.textContent : "";
          return {
            kind: "text",
            text,
          };
        }

        if (node.nodeType !== Node.ELEMENT_NODE) {
          return null;
        }

        const element = node;
        const projection = {
          kind: "element",
          tag: normalizeUiTag(element.tagName),
          children: [],
        };

        const className = typeof element.className === "string"
          ? element.className.trim()
          : "";
        if (className.length > 0) {
          projection.className = className;
        }

        const declaredAction = element.getAttribute("data-pi-action");
        if (declaredAction) {
          const actionId = registerUiAction(surface, declaredAction, element, surfaceActions);
          if (actionId) {
            projection.actionId = actionId;
          }
        }

        for (const child of element.childNodes) {
          const projectedChild = projectUiNode(child, surface, surfaceActions, depth + 1);
          if (!projectedChild) {
            continue;
          }

          projection.children.push(projectedChild);
        }

        return projection;
      }

      function projectSurfaceUi(surface, element, widgetId) {
        const surfaceActions = surface === "overlay"
          ? overlayActionIds
          : getWidgetSurfaceActions(widgetId || LEGACY_WIDGET_ID);

        clearSurfaceActions(surfaceActions);

        const projected = projectUiNode(element, surface, surfaceActions, 0);
        if (projected) {
          return projected;
        }

        return {
          kind: "text",
          text: element && typeof element.textContent === "string"
            ? element.textContent
            : "",
        };
      }

      async function runDeactivate() {
        const failures = [];

        for (let i = cleanups.length - 1; i >= 0; i -= 1) {
          const cleanup = cleanups[i];
          try {
            await cleanup();
          } catch (error) {
            failures.push(getErrorMessage(error));
          }
        }

        if (typeof moduleDeactivate === "function") {
          try {
            await moduleDeactivate();
          } catch (error) {
            failures.push(getErrorMessage(error));
          }
        }

        for (const subscriptionId of agentEventHandlers.keys()) {
          requestHost("unsubscribe_agent_events", { subscriptionId })
            .catch(() => {
              // ignore
            });
        }

        agentEventHandlers.clear();
        clearSurfaceActions(overlayActionIds);
        clearSurfaceActions(widgetActionIds);
        clearAllWidgetActions();

        if (failures.length > 0) {
          throw new Error('Extension cleanup failed:\\n- ' + failures.join('\\n- '));
        }
      }

      async function handleHostRequest(message) {
        const { method, requestId, params } = message;

        try {
          if (method === "invoke_command") {
            const payload = typeof params === "object" && params !== null ? params : {};
            const commandId = typeof payload.commandId === "string" ? payload.commandId : "";
            const args = typeof payload.args === "string" ? payload.args : "";

            const handler = commandHandlers.get(commandId);
            if (typeof handler !== "function") {
              throw new Error('Unknown sandbox command id: ' + commandId);
            }

            await handler(args);
            respondToHost(requestId, true, null);
            return;
          }

          if (method === "invoke_tool") {
            const payload = typeof params === "object" && params !== null ? params : {};
            const toolId = typeof payload.toolId === "string" ? payload.toolId : "";

            const execute = toolHandlers.get(toolId);
            if (typeof execute !== "function") {
              throw new Error('Unknown sandbox tool id: ' + toolId);
            }

            const result = await execute(payload.params);
            respondToHost(requestId, true, result);
            return;
          }

          if (method === "ui_action") {
            const payload = typeof params === "object" && params !== null ? params : {};
            const actionId = typeof payload.actionId === "string" ? payload.actionId : "";

            const handler = uiActionHandlers.get(actionId);
            if (typeof handler !== "function") {
              throw new Error('Unknown sandbox UI action id: ' + actionId);
            }

            await handler();
            respondToHost(requestId, true, null);
            return;
          }

          if (method === "deactivate") {
            await runDeactivate();
            respondToHost(requestId, true, null);
            return;
          }

          throw new Error('Unsupported host request method: ' + method);
        } catch (error) {
          respondToHost(requestId, false, getErrorMessage(error));
        }
      }

      function handleHostEvent(message) {
        if (message.event !== "agent_event") {
          return;
        }

        const data = typeof message.data === "object" && message.data !== null ? message.data : {};
        const subscriptionId = typeof data.subscriptionId === "string" ? data.subscriptionId : "";

        if (!subscriptionId) {
          return;
        }

        const handler = agentEventHandlers.get(subscriptionId);
        if (typeof handler !== "function") {
          return;
        }

        try {
          handler(data.event);
        } catch (error) {
          console.warn('[pi] sandbox agent event handler failed:', getErrorMessage(error));
        }
      }

      function handleHostMessage(event) {
        const message = event.data;
        if (!message || typeof message !== "object") {
          return;
        }

        if (message.channel !== config.channel || message.instanceId !== config.instanceId) {
          return;
        }

        if (message.direction !== "host_to_sandbox") {
          return;
        }

        if (message.kind === "response") {
          const pending = pendingHostRequests.get(message.requestId);
          if (!pending) {
            return;
          }

          pendingHostRequests.delete(message.requestId);
          if (message.ok) {
            pending.resolve(message.result);
          } else {
            pending.reject(new Error(typeof message.error === "string" ? message.error : "Sandbox host request failed."));
          }

          return;
        }

        if (message.kind === "request") {
          void handleHostRequest(message);
          return;
        }

        if (message.kind === "event") {
          handleHostEvent(message);
        }
      }

      window.addEventListener("message", (event) => {
        if (event.source !== parent) {
          return;
        }

        const message = event.data;
        if (!message || typeof message !== "object") {
          return;
        }

        if (message.channel !== config.channel || message.instanceId !== config.instanceId) {
          return;
        }

        if (message.direction !== "host_to_sandbox" || message.kind !== config.bootstrapKind) {
          return;
        }

        const port = event.ports[0];
        if (!(port instanceof MessagePort) || hostPort) {
          return;
        }

        hostPort = port;
        hostPort.addEventListener("message", handleHostMessage);
        hostPort.start();

        void activateExtension().catch((error) => {
          sendEvent("error", { message: getErrorMessage(error) });
        });
      });

      function queueActivationOp(promise) {
        if (activating) {
          activationOps.push(promise);
          return;
        }

        promise.catch((error) => {
          console.warn('[pi] sandbox host operation failed:', getErrorMessage(error));
        });
      }

      function makeApi() {
        return {
          registerCommand(name, cmd) {
            const normalizedName = typeof name === "string" ? name.trim() : "";
            if (!normalizedName) {
              throw new Error('Extension command name cannot be empty');
            }

            if (!cmd || typeof cmd !== "object") {
              throw new Error('registerCommand requires a command definition');
            }

            if (typeof cmd.handler !== "function") {
              throw new Error('registerCommand handler must be a function');
            }

            const description = typeof cmd.description === "string" ? cmd.description : "";
            const busyAllowed = typeof cmd.busyAllowed === "boolean" ? cmd.busyAllowed : true;
            const commandId = 'cmd-' + String(nextRequestId++);
            commandHandlers.set(commandId, cmd.handler);

            queueActivationOp(requestHost("register_command", {
              commandId,
              name: normalizedName,
              description,
              busyAllowed,
            }));
          },

          registerTool(name, tool) {
            const normalizedName = typeof name === "string" ? name.trim() : "";
            if (!normalizedName) {
              throw new Error('Extension tool name cannot be empty');
            }

            if (!tool || typeof tool !== "object") {
              throw new Error('registerTool requires a tool definition');
            }

            if (typeof tool.execute !== "function") {
              if (typeof tool.handler === "function") {
                throw new Error('registerTool execute must be a function (did you mean "execute" instead of "handler"?)');
              }

              throw new Error('registerTool execute must be a function');
            }

            const requiresConnection = (() => {
              if (typeof tool.requiresConnection === "string") {
                return [tool.requiresConnection];
              }

              if (Array.isArray(tool.requiresConnection)) {
                for (const entry of tool.requiresConnection) {
                  if (typeof entry !== "string") {
                    throw new Error('registerTool requiresConnection entries must be strings');
                  }
                }

                return tool.requiresConnection;
              }

              if (typeof tool.requiresConnection === "undefined") {
                return undefined;
              }

              throw new Error('registerTool requiresConnection must be a string or array of strings');
            })();

            const toolId = 'tool-' + String(nextRequestId++);
            toolHandlers.set(toolId, (params) => tool.execute(params));

            queueActivationOp(requestHost("register_tool", {
              toolId,
              name: normalizedName,
              label: typeof tool.label === "string" ? tool.label : normalizedName,
              description: typeof tool.description === "string" ? tool.description : "",
              parameters: tool.parameters,
              requiresConnection,
            }));
          },

          unregisterTool(name) {
            const normalizedName = typeof name === "string" ? name.trim() : "";
            if (!normalizedName) {
              throw new Error('Extension tool name cannot be empty');
            }

            queueActivationOp(requestHost("unregister_tool", {
              name: normalizedName,
            }));
          },

          connections: {
            register(definition) {
              if (!definition || typeof definition !== "object") {
                throw new Error('connections.register requires a definition object');
              }

              const rawConnectionId = typeof definition.id === "string"
                ? definition.id.trim()
                : "";

              if (!rawConnectionId) {
                throw new Error('connections.register requires definition.id');
              }

              queueActivationOp(requestHost("connections_register", { definition }));

              const ownerId = config.instanceId.includes(".")
                ? config.instanceId.slice(0, config.instanceId.lastIndexOf("."))
                : config.instanceId;

              const ownerPrefix = ownerId.toLowerCase() + ".";
              const normalizedConnectionId = rawConnectionId.toLowerCase();

              if (normalizedConnectionId.startsWith(ownerPrefix)) {
                return normalizedConnectionId;
              }

              return ownerPrefix + normalizedConnectionId;
            },

            unregister(connectionId) {
              const normalizedConnectionId = typeof connectionId === "string"
                ? connectionId.trim()
                : "";

              if (!normalizedConnectionId) {
                throw new Error('connections.unregister requires a non-empty connection id');
              }

              queueActivationOp(requestHost("connections_unregister", {
                connectionId: normalizedConnectionId,
              }));
            },

            list() {
              return requestHost("connections_list", {});
            },

            get(connectionId) {
              const normalizedConnectionId = typeof connectionId === "string"
                ? connectionId.trim()
                : "";

              if (!normalizedConnectionId) {
                throw new Error('connections.get requires a non-empty connection id');
              }

              return requestHost("connections_get", {
                connectionId: normalizedConnectionId,
              });
            },

            getSecrets(connectionId) {
              const normalizedConnectionId = typeof connectionId === "string"
                ? connectionId.trim()
                : "";

              if (!normalizedConnectionId) {
                throw new Error('connections.getSecrets requires a non-empty connection id');
              }

              return requestHost("connections_get_secrets", {
                connectionId: normalizedConnectionId,
              });
            },

            setSecrets(connectionId, secrets) {
              const normalizedConnectionId = typeof connectionId === "string"
                ? connectionId.trim()
                : "";

              if (!normalizedConnectionId) {
                throw new Error('connections.setSecrets requires a non-empty connection id');
              }

              if (!secrets || typeof secrets !== "object" || Array.isArray(secrets)) {
                throw new Error('connections.setSecrets requires a secrets object');
              }

              return requestHost("connections_set_secrets", {
                connectionId: normalizedConnectionId,
                secrets,
              });
            },

            clearSecrets(connectionId) {
              const normalizedConnectionId = typeof connectionId === "string"
                ? connectionId.trim()
                : "";

              if (!normalizedConnectionId) {
                throw new Error('connections.clearSecrets requires a non-empty connection id');
              }

              return requestHost("connections_clear_secrets", {
                connectionId: normalizedConnectionId,
              });
            },

            markValidated(connectionId) {
              const normalizedConnectionId = typeof connectionId === "string"
                ? connectionId.trim()
                : "";

              if (!normalizedConnectionId) {
                throw new Error('connections.markValidated requires a non-empty connection id');
              }

              return requestHost("connections_mark_validated", {
                connectionId: normalizedConnectionId,
              });
            },

            markInvalid(connectionId, reason) {
              const normalizedConnectionId = typeof connectionId === "string"
                ? connectionId.trim()
                : "";

              const normalizedReason = typeof reason === "string"
                ? reason.trim()
                : "";

              if (!normalizedConnectionId) {
                throw new Error('connections.markInvalid requires a non-empty connection id');
              }

              if (!normalizedReason) {
                throw new Error('connections.markInvalid requires a non-empty reason');
              }

              return requestHost("connections_mark_invalid", {
                connectionId: normalizedConnectionId,
                reason: normalizedReason,
              });
            },

            markStatus(connectionId, status, reason) {
              const normalizedConnectionId = typeof connectionId === "string"
                ? connectionId.trim()
                : "";

              if (!normalizedConnectionId) {
                throw new Error('connections.markStatus requires a non-empty connection id');
              }

              if (
                status !== "connected"
                && status !== "missing"
                && status !== "invalid"
                && status !== "error"
              ) {
                throw new Error('connections.markStatus status must be connected|missing|invalid|error');
              }

              return requestHost("connections_mark_status", {
                connectionId: normalizedConnectionId,
                status,
                reason: typeof reason === "string" ? reason : undefined,
              });
            },
          },

          models: {
            registerProvider(definition) {
              if (!definition || typeof definition !== "object") {
                throw new Error('models.registerProvider requires a definition object');
              }

              const rawProviderId = typeof definition.id === "string"
                ? definition.id.trim().toLowerCase()
                : "";
              if (!rawProviderId) {
                throw new Error('models.registerProvider requires definition.id');
              }

              queueActivationOp(requestHost("model_provider_register", { definition }));

              const ownerId = config.instanceId.includes(".")
                ? config.instanceId.slice(0, config.instanceId.lastIndexOf("."))
                : config.instanceId;
              const ownerPrefix = ownerId.toLowerCase() + ".";
              return rawProviderId.startsWith(ownerPrefix)
                ? rawProviderId
                : ownerPrefix + rawProviderId;
            },

            unregisterProvider(providerId) {
              const normalizedProviderId = typeof providerId === "string"
                ? providerId.trim()
                : "";
              if (!normalizedProviderId) {
                throw new Error('models.unregisterProvider requires a non-empty provider id');
              }

              queueActivationOp(requestHost("model_provider_unregister", {
                providerId: normalizedProviderId,
              }));
            },

            refresh() {
              return requestHost("model_providers_refresh", {});
            },
          },

          agent: {
            get raw() {
              throw new Error('api.agent is not available in sandbox runtime. Use onAgentEvent() and explicit APIs.');
            },

            injectContext(content) {
              queueActivationOp(requestHost("agent_inject_context", {
                content: typeof content === "string" ? content : String(content),
              }));
            },

            steer(content) {
              queueActivationOp(requestHost("agent_steer", {
                content: typeof content === "string" ? content : String(content),
              }));
            },

            followUp(content) {
              queueActivationOp(requestHost("agent_follow_up", {
                content: typeof content === "string" ? content : String(content),
              }));
            },
          },

          llm: {
            complete(request) {
              return requestHost("llm_complete", {
                request,
              });
            },
          },

          http: {
            fetch(url, options) {
              return requestHost("http_fetch", {
                url,
                options,
              });
            },
          },

          storage: {
            get(key) {
              return requestHost("storage_get", { key });
            },
            set(key, value) {
              return requestHost("storage_set", { key, value });
            },
            delete(key) {
              return requestHost("storage_delete", { key });
            },
            keys() {
              return requestHost("storage_keys", {});
            },
          },

          clipboard: {
            writeText(text) {
              return requestHost("clipboard_write_text", {
                text: typeof text === "string" ? text : String(text),
              });
            },
          },

          skills: {
            list() {
              return requestHost("skills_list", {});
            },
            read(name) {
              return requestHost("skills_read", { name });
            },
            install(name, markdown) {
              return requestHost("skills_install", { name, markdown });
            },
            uninstall(name) {
              return requestHost("skills_uninstall", { name });
            },
          },

          download: {
            download(filename, content, mimeType) {
              queueActivationOp(requestHost("download_file", {
                filename,
                content,
                mimeType,
              }));
            },
          },

          overlay: {
            show(el) {
              const tree = projectSurfaceUi("overlay", el);
              queueActivationOp(requestHost("overlay_show", { tree }));
            },
            dismiss() {
              clearSurfaceActions(overlayActionIds);
              queueActivationOp(requestHost("overlay_dismiss", {}));
            },
          },

          widget: {
            show(el) {
              if (config.widgetApiV2Enabled) {
                const tree = projectSurfaceUi("widget", el, LEGACY_WIDGET_ID);
                queueActivationOp(requestHost("widget_upsert", {
                  widgetId: LEGACY_WIDGET_ID,
                  tree,
                  placement: "above-input",
                  order: 0,
                }));
                return;
              }

              const tree = projectSurfaceUi("widget", el, LEGACY_WIDGET_ID);
              queueActivationOp(requestHost("widget_show", { tree }));
            },
            dismiss() {
              if (config.widgetApiV2Enabled) {
                clearWidgetActions(LEGACY_WIDGET_ID);
                queueActivationOp(requestHost("widget_remove", { widgetId: LEGACY_WIDGET_ID }));
                return;
              }

              clearSurfaceActions(widgetActionIds);
              queueActivationOp(requestHost("widget_dismiss", {}));
            },
            upsert(spec) {
              if (!config.widgetApiV2Enabled) {
                throw new Error('Widget API v2 is disabled. Enable /experimental on extension-widget-v2.');
              }

              const payload = spec && typeof spec === "object" ? spec : null;
              if (!payload) {
                throw new Error("widget.upsert requires a widget spec object");
              }

              const widgetId = typeof payload.id === "string" ? payload.id.trim() : "";
              if (!widgetId) {
                throw new Error("widget.upsert requires a non-empty id");
              }

              if (!(payload.el instanceof HTMLElement)) {
                throw new Error("widget.upsert requires an HTMLElement in spec.el");
              }

              const tree = projectSurfaceUi("widget", payload.el, widgetId);

              queueActivationOp(requestHost("widget_upsert", {
                widgetId,
                tree,
                title: typeof payload.title === "string" ? payload.title : undefined,
                placement: payload.placement === "above-input" || payload.placement === "below-input"
                  ? payload.placement
                  : undefined,
                order: typeof payload.order === "number" ? payload.order : undefined,
                collapsible: typeof payload.collapsible === "boolean" ? payload.collapsible : undefined,
                collapsed: typeof payload.collapsed === "boolean" ? payload.collapsed : undefined,
                minHeightPx: typeof payload.minHeightPx === "number"
                  ? payload.minHeightPx
                  : payload.minHeightPx === null
                    ? null
                    : undefined,
                maxHeightPx: typeof payload.maxHeightPx === "number"
                  ? payload.maxHeightPx
                  : payload.maxHeightPx === null
                    ? null
                    : undefined,
              }));
            },
            remove(id) {
              if (!config.widgetApiV2Enabled) {
                throw new Error('Widget API v2 is disabled. Enable /experimental on extension-widget-v2.');
              }

              const widgetId = typeof id === "string" ? id.trim() : "";
              if (!widgetId) {
                throw new Error("widget.remove requires a non-empty id");
              }

              clearWidgetActions(widgetId);
              queueActivationOp(requestHost("widget_remove", { widgetId }));
            },
            clear() {
              if (!config.widgetApiV2Enabled) {
                throw new Error('Widget API v2 is disabled. Enable /experimental on extension-widget-v2.');
              }

              clearAllWidgetActions();
              queueActivationOp(requestHost("widget_clear", {}));
            },
          },

          toast(message) {
            queueActivationOp(requestHost("toast", {
              message: typeof message === "string" ? message : String(message),
            }));
          },

          onAgentEvent(handler) {
            if (typeof handler !== "function") {
              throw new Error('onAgentEvent requires a function handler');
            }

            const subscriptionId = 'ev-' + String(nextRequestId++);
            agentEventHandlers.set(subscriptionId, handler);

            queueActivationOp(requestHost("subscribe_agent_events", { subscriptionId }));

            return () => {
              agentEventHandlers.delete(subscriptionId);
              requestHost("unsubscribe_agent_events", { subscriptionId })
                .catch(() => {
                  // ignore unsubscribe failures
                });
            };
          },
        };
      }

      async function importExtensionModule() {
        if (config.source.kind === "inline") {
          const blob = new Blob([config.source.code], { type: 'text/javascript' });
          const blobUrl = URL.createObjectURL(blob);

          try {
            return await import(blobUrl);
          } finally {
            URL.revokeObjectURL(blobUrl);
          }
        }

        return import(config.source.specifier);
      }

      async function activateExtension() {
        const importedModule = await importExtensionModule();

        const activate = typeof importedModule.activate === "function"
          ? importedModule.activate
          : typeof importedModule.default === "function"
            ? importedModule.default
            : null;

        if (!activate) {
          throw new Error('Extension module "' + config.extensionName + '" must export an activate(api) function');
        }

        moduleDeactivate = typeof importedModule.deactivate === "function"
          ? importedModule.deactivate
          : null;

        const activationResult = await activate(makeApi());
        cleanups = collectActivationCleanups(activationResult);

        activating = false;
        await Promise.all(activationOps);

        sendEvent("ready", null);
      }
    <\/script>
  </body>
</html>`}var P=`pi-widget-slot`,F=r({overlayId:i,cardClassName:`pi-welcome-card pi-overlay-card`,zIndex:260});function I(e){return{kind:`element`,tag:`pre`,className:`pi-overlay-code`,children:[{kind:`text`,text:e}]}}function L(e,t){let n=F.ensure(),r=document.createElement(`div`);return o(r,e,t),n.card.replaceChildren(r),n.overlay.isConnected||n.mount(),new Set(s(e))}function R(){F.dismiss()}function z(){let e=document.getElementById(P);if(e)return e;let t=document.querySelector(`.pi-input-area`);if(!t)return null;let n=t.parentElement;return n?(e=document.createElement(`div`),e.id=P,e.className=`pi-widget-slot`,n.insertBefore(e,t),e):null}function B(e,t){let n=z();if(!n)return new Set;let r=document.createElement(`div`);r.className=`pi-overlay-surface`;let i=document.createElement(`div`);return o(i,e,t),r.appendChild(i),n.replaceChildren(r),n.style.display=`flex`,new Set(s(e))}function V(){let e=document.getElementById(P);e&&(e.style.display=`none`,e.replaceChildren())}function H(e){let t=document.createElement(`div`);return o(t,e.node,e.onAction),w({ownerId:e.ownerId,id:e.widgetId,element:t,...e.title===void 0?{}:{title:e.title},...e.placement===void 0?{}:{placement:e.placement},...e.order===void 0?{}:{order:e.order},...e.collapsible===void 0?{}:{collapsible:e.collapsible},...e.collapsed===void 0?{}:{collapsed:e.collapsed},...e.minHeightPx===void 0?{}:{minHeightPx:e.minHeightPx},...e.maxHeightPx===void 0?{}:{maxHeightPx:e.maxHeightPx}}),new Set(s(e.node))}function U(e){return typeof e==`object`&&!!e&&!Array.isArray(e)}function W(e){return e instanceof Error&&e.message.trim().length>0?e.message:String(e)}function G(e){return typeof e==`string`?e:``}function K(e,t){if(typeof e!=`string`||e.trim().length===0)throw Error(`${t} must be a non-empty string.`);return e.trim()}function q(e,t){if(!U(e))throw Error(`${t} must be an object.`);return e}function le(e){return typeof e!=`number`||Number.isNaN(e)||!Number.isFinite(e)?null:e}function J(e){if(e!==void 0){if(e===null)return null;if(!(typeof e!=`number`||Number.isNaN(e)||!Number.isFinite(e)))return e}}function ue(e){if(e===`above-input`||e===`below-input`)return e}function Y(e){return typeof e==`boolean`?e:void 0}function de(e){if(!U(e))throw Error(`llm_complete request must be an object.`);let t=e.messages;if(!Array.isArray(t))throw Error(`llm_complete request.messages must be an array.`);let n=[];for(let e of t){if(!U(e))throw Error(`llm_complete messages entries must be objects.`);let t=e.role,r=e.content;if(t!==`user`&&t!==`assistant`||typeof r!=`string`)throw Error(`llm_complete messages entries must contain role + string content.`);n.push({role:t,content:r})}let r=typeof e.model==`string`?e.model:void 0,i=typeof e.systemPrompt==`string`?e.systemPrompt:void 0,a=typeof e.maxTokens==`number`?e.maxTokens:void 0;return{...r===void 0?{}:{model:r},...i===void 0?{}:{systemPrompt:i},messages:n,...a===void 0?{}:{maxTokens:a}}}function fe(e){return e===`GET`||e===`POST`||e===`PUT`||e===`PATCH`||e===`DELETE`||e===`HEAD`?e:void 0}function pe(e){if(!U(e))return;let t=e.headers,n;if(U(t)){n={};for(let[e,r]of Object.entries(t))typeof r==`string`&&(n[e]=r)}let r=typeof e.connection==`string`?e.connection.trim():``,i=fe(e.method),a=typeof e.body==`string`?e.body:void 0,o=typeof e.timeoutMs==`number`?e.timeoutMs:void 0;return{...i===void 0?{}:{method:i},...n===void 0?{}:{headers:n},...a===void 0?{}:{body:a},...o===void 0?{}:{timeoutMs:o},...r.length>0?{connection:r}:{}}}function me(e){return U(e)&&t in e}function X(e){if(me(e))return e;if(!U(e))throw Error(`register_tool parameters must be an object schema.`);return n.Unsafe(e)}function he(e){let t=[];if(U(e)&&Array.isArray(e.content))for(let n of e.content)U(n)&&n.type===`text`&&typeof n.text==`string`&&t.push({type:`text`,text:n.text});if(t.length===0){let n=U(e)&&Array.isArray(e.content)?`Sandbox tool returned non-text content; showing serialized payload instead.`:`Sandbox tool returned an invalid payload; showing serialized payload instead.`;t.push({type:`text`,text:`${n}\n\n\`\`\`json\n${JSON.stringify(e,null,2)}\n\`\`\``})}return{content:t,details:U(e)&&Object.prototype.hasOwnProperty.call(e,`details`)?e.details:void 0}}var ge=e({activateExtensionInSandbox:()=>$,normalizeSandboxToolParameters:()=>X});function _e(e){return typeof e==`object`&&!!e&&!Array.isArray(e)}var Z=`__legacy__`;function Q(e){if(e===`connected`||e===`missing`||e===`invalid`||e===`error`)return e;throw Error(`Invalid connection status.`)}function ve(e){let t=q(e,`connection secrets`),n={};for(let[e,r]of Object.entries(t)){if(typeof r!=`string`)throw Error(`Connection secret field \"${e}\" must be a string.`);n[e]=r}return n}function ye(e){if(e==null)return;let t=q(e,`connection definition httpAuth`);if(t.placement!==`header`)throw Error(`connection definition httpAuth.placement must be "header".`);let n=K(t.headerName,`httpAuth.headerName`),r=K(t.valueTemplate,`httpAuth.valueTemplate`);if(!Array.isArray(t.allowedHosts))throw Error(`connection definition httpAuth.allowedHosts must be an array.`);let i=[];for(let[e,n]of t.allowedHosts.entries()){if(typeof n!=`string`)throw Error(`httpAuth.allowedHosts[${e}] must be a string.`);let t=n.trim().toLowerCase();if(t.length===0)throw Error(`httpAuth.allowedHosts[${e}] cannot be empty.`);i.push(t)}if(i.length===0)throw Error(`connection definition httpAuth.allowedHosts must contain at least one host.`);return{placement:`header`,headerName:n,valueTemplate:r,allowedHosts:i}}function be(e){let t=q(e,`connection definition`),n=K(t.title,`title`),r=K(t.id,`id`),i=K(t.capability,`capability`),a=t.authKind;if(a!==`api_key`&&a!==`bearer_token`&&a!==`oauth`&&a!==`custom`)throw Error(`connection definition authKind must be one of: api_key, bearer_token, oauth, custom.`);if(!Array.isArray(t.secretFields))throw Error(`connection definition secretFields must be an array.`);let o=t.secretFields.map((e,t)=>{let n=q(e,`secretFields[${t}]`),r=K(n.id,`secretFields[${t}].id`),i=K(n.label,`secretFields[${t}].label`),a=n.required;if(typeof a!=`boolean`)throw Error(`secretFields[${t}].required must be a boolean.`);let o=n.maskInUi;if(o!==void 0&&typeof o!=`boolean`)throw Error(`secretFields[${t}].maskInUi must be a boolean when provided.`);return{id:r,label:i,required:a,...o===void 0?{}:{maskInUi:o}}}),s=t.setupHint,c=typeof s==`string`&&s.trim().length>0?s.trim():void 0,l=ye(t.httpAuth);return{id:r,title:n,capability:i,authKind:a,secretFields:o,...l===void 0?{}:{httpAuth:l},...c===void 0?{}:{setupHint:c}}}function xe(e){let t=q(e,`model provider definition`),n=K(t.id,`provider.id`),r=K(t.name,`provider.name`),i=K(t.baseUrl,`provider.baseUrl`),a=t.api;if(a!==`openai-completions`&&a!==`openai-responses`&&a!==`anthropic-messages`)throw Error(`provider.api must be openai-completions, openai-responses or anthropic-messages.`);if(!Array.isArray(t.models))throw Error(`provider.models must be an array.`);let o=t.models.map((e,t)=>{let n=q(e,`provider.models[${t}]`),r=K(n.id,`provider.models[${t}].id`),i=typeof n.name==`string`&&n.name.trim().length>0?n.name.trim():void 0,a=n.reasoning;if(a!==void 0&&typeof a!=`boolean`)throw Error(`provider.models[${t}].reasoning must be a boolean.`);let o;if(n.input!==void 0){if(!Array.isArray(n.input))throw Error(`provider.models[${t}].input must be an array.`);o=[];for(let e of n.input){if(e!==`text`&&e!==`image`)throw Error(`provider.models[${t}].input entries must be text or image.`);o.push(e===`text`?`text`:`image`)}}let s=J(n.contextWindow),c=J(n.maxTokens);if(s===null||c===null)throw Error(`provider.models[${t}] token limits must be finite numbers.`);return{id:r,...i===void 0?{}:{name:i},...a===void 0?{}:{reasoning:a},...o===void 0?{}:{input:o},...s===void 0?{}:{contextWindow:s},...c===void 0?{}:{maxTokens:c}}}),s=typeof t.modelsUrl==`string`&&t.modelsUrl.trim().length>0?t.modelsUrl.trim():void 0,c=typeof t.connection==`string`&&t.connection.trim().length>0?t.connection.trim():void 0,l=typeof t.apiKeySecret==`string`&&t.apiKeySecret.trim().length>0?t.apiKeySecret.trim():void 0,u=t.allowKeyless;if(u!==void 0&&typeof u!=`boolean`)throw Error(`provider.allowKeyless must be a boolean.`);return{id:n,name:r,api:a,baseUrl:i,models:o,...s===void 0?{}:{modelsUrl:s},...c===void 0?{}:{connection:c},...l===void 0?{}:{apiKeySecret:l},...u===void 0?{}:{allowKeyless:u}}}var Se=class{constructor(e){this.pendingRequests=new Map,this.eventSubscriptions=new Map,this.overlayActionIds=new Set,this.widgetActionIdsByWidgetId=new Map,this.onIframeLoad=()=>{this.bootstrapSandboxPort()},this.onPortMessage=e=>{this.handlePortMessage(e)},this.resolveReady=null,this.rejectReady=null,this.nextRequestId=1,this.disposed=!1,this.port=null,this.options=e,this.widgetOwnerId=typeof e.widgetOwnerId==`string`&&e.widgetOwnerId.trim().length>0?e.widgetOwnerId.trim():e.instanceId,this.widgetApiV2Enabled=e.widgetApiV2Enabled===!0,this.readyPromise=new Promise((e,t)=>{this.resolveReady=e,this.rejectReady=t}),this.iframe=document.createElement(`iframe`),this.iframe.setAttribute(`sandbox`,`allow-scripts`),this.iframe.setAttribute(`aria-hidden`,`true`),this.iframe.tabIndex=-1,this.iframe.style.display=`none`,this.iframe.addEventListener(`load`,this.onIframeLoad,{once:!0}),this.iframe.srcdoc=N({instanceId:this.options.instanceId,extensionName:this.options.extensionName,source:this.options.source,widgetApiV2Enabled:this.widgetApiV2Enabled}),document.body.appendChild(this.iframe)}async waitUntilReady(){let e=setTimeout(()=>{(this.resolveReady||this.rejectReady)&&(this.rejectReady?.(Error(`Sandbox extension bootstrap timed out.`)),this.resolveReady=null,this.rejectReady=null)},O);try{await this.readyPromise}finally{clearTimeout(e)}}async dispose(e){if(!this.disposed){if(this.disposed=!0,e)try{await this.callSandbox(`deactivate`,{},{allowWhenDisposed:!0})}catch(e){console.warn(`[pi] Sandbox deactivate failed: ${W(e)}`)}for(let e of this.eventSubscriptions.values())try{e()}catch{}this.eventSubscriptions.clear();for(let e of this.pendingRequests.values())clearTimeout(e.timeoutId),e.reject(Error(`Sandbox runtime disposed before response.`));this.pendingRequests.clear(),this.overlayActionIds.clear(),this.widgetActionIdsByWidgetId.clear(),R(),this.widgetApiV2Enabled?E(this.widgetOwnerId):V(),this.port?.removeEventListener(`message`,this.onPortMessage),this.port?.close(),this.port=null,this.iframe.remove()}}bootstrapSandboxPort(){if(this.disposed||this.port)return;let e=this.iframe.contentWindow;if(!e){this.rejectReady?.(Error(`Sandbox frame is not ready.`)),this.resolveReady=null,this.rejectReady=null;return}let t=new MessageChannel,n=t.port1;this.port=n,n.addEventListener(`message`,this.onPortMessage),n.start();let r={channel:D,instanceId:this.options.instanceId,direction:`host_to_sandbox`,kind:k};try{e.postMessage(r,`*`,[t.port2])}catch(e){n.removeEventListener(`message`,this.onPortMessage),n.close(),this.port=null,this.rejectReady?.(Error(`Sandbox bridge bootstrap failed: ${W(e)}`)),this.resolveReady=null,this.rejectReady=null}}getSandboxPort(){if(!this.port)throw Error(`Sandbox bridge is not ready.`);return this.port}async callSandbox(e,t,n){if(this.disposed&&!n?.allowWhenDisposed)throw Error(`Sandbox runtime is already disposed.`);let r=`req-${this.nextRequestId}`;return this.nextRequestId+=1,new Promise((n,i)=>{let a=setTimeout(()=>{this.pendingRequests.delete(r),i(Error(`Sandbox request timed out: ${e}`))},O);this.pendingRequests.set(r,{resolve:n,reject:i,timeoutId:a});let o={channel:D,instanceId:this.options.instanceId,direction:`host_to_sandbox`,kind:`request`,requestId:r,method:e,params:t};this.getSandboxPort().postMessage(o)})}sendResponse(e,t,n){if(!this.port)return;let r={channel:D,instanceId:this.options.instanceId,direction:`host_to_sandbox`,kind:`response`,requestId:e,ok:t};t?r.result=n:r.error=typeof n==`string`?n:`Unknown host error`,this.port.postMessage(r)}sendEvent(e,t){if(!this.port)return;let n={channel:D,instanceId:this.options.instanceId,direction:`host_to_sandbox`,kind:`event`,event:e,data:t};this.port.postMessage(n)}replaceActionIds(e,t){e.clear();for(let n of t)e.add(n)}replaceWidgetActionIds(e,t){this.widgetActionIdsByWidgetId.set(e,new Set(t))}clearWidgetActionIds(e){this.widgetActionIdsByWidgetId.delete(e)}clearAllWidgetActionIds(){this.widgetActionIdsByWidgetId.clear()}dispatchSandboxUiAction(e){this.callSandbox(`ui_action`,{actionId:e}).catch(e=>{console.warn(`[pi] Sandbox UI action failed: ${W(e)}`)})}handlePortMessage(e){let t=e.data;if(j(t)&&t.instanceId===this.options.instanceId&&t.direction===`sandbox_to_host`){if(t.kind===`response`){let e=this.pendingRequests.get(t.requestId);if(!e)return;this.pendingRequests.delete(t.requestId),clearTimeout(e.timeoutId),t.ok?e.resolve(t.result):e.reject(Error(typeof t.error==`string`?t.error:`Sandbox request failed.`));return}if(t.kind===`event`){if(t.event===`ready`){this.resolveReady?.(),this.resolveReady=null,this.rejectReady=null;return}if(t.event===`error`){let e=_e(t.data)?t.data:null,n=e&&typeof e.message==`string`?e.message:`Sandbox bootstrap failed.`;this.rejectReady?.(Error(n)),this.resolveReady=null,this.rejectReady=null}return}this.handleSandboxRequest(t)}}assertCapability(e){if(!this.options.isCapabilityEnabled(e))throw Error(this.options.formatCapabilityError(e))}async handleSandboxRequest(e){let{method:t,requestId:n,params:r}=e;try{switch(t){case`register_command`:{this.assertCapability(`commands.register`);let e=q(r,`register_command params`),t=K(e.commandId,`commandId`),i=K(e.name,`name`),a=typeof e.description==`string`?e.description:``,o=typeof e.busyAllowed!=`boolean`||e.busyAllowed;this.options.registerCommand(i,{description:a,busyAllowed:o,handler:async e=>{await this.callSandbox(`invoke_command`,{commandId:t,args:e})}}),this.sendResponse(n,!0,null);return}case`register_tool`:{this.assertCapability(`tools.register`);let e=q(r,`register_tool params`),t=K(e.toolId,`toolId`),i=K(e.name,`name`),a=typeof e.label==`string`&&e.label.trim().length>0?e.label.trim():i,o=typeof e.description==`string`?e.description:``,s=e.parameters,c=X(s),l=e.requiresConnection,u;if(l!==void 0){if(!Array.isArray(l))throw Error(`register_tool requiresConnection must be an array of strings.`);let e=[];for(let t of l){if(typeof t!=`string`)throw Error(`register_tool requiresConnection entries must be strings.`);let n=t.trim().toLowerCase();if(n.length===0)continue;let r=`${this.widgetOwnerId.toLowerCase()}.`,i=n.startsWith(r)?n:`${r}${n}`;e.push(i)}u=e.length>0?Array.from(new Set(e)):void 0}let d={name:i,label:a,description:o,parameters:c,execute:async(e,n)=>he(await this.callSandbox(`invoke_tool`,{toolId:t,params:n}))};u&&u.length>0&&Reflect.set(d,`requiresConnection`,u),this.options.registerTool(d),this.sendResponse(n,!0,null);return}case`unregister_tool`:{this.assertCapability(`tools.register`);let e=K(q(r,`unregister_tool params`).name,`name`);this.options.unregisterTool(e),this.sendResponse(n,!0,null);return}case`model_provider_register`:{this.assertCapability(`models.register`);let e=xe(q(r,`model_provider_register params`).definition),t=this.options.registerModelProvider(e);this.sendResponse(n,!0,{providerId:t});return}case`model_provider_unregister`:{this.assertCapability(`models.register`);let e=K(q(r,`model_provider_unregister params`).providerId,`providerId`);this.options.unregisterModelProvider(e),this.sendResponse(n,!0,null);return}case`model_providers_refresh`:this.assertCapability(`models.register`),await this.options.refreshModelProviders(),this.sendResponse(n,!0,null);return;case`llm_complete`:{this.assertCapability(`llm.complete`);let e=de(q(r,`llm_complete params`).request),t=await this.options.llmComplete(e);this.sendResponse(n,!0,t);return}case`http_fetch`:{this.assertCapability(`http.fetch`);let e=q(r,`http_fetch params`),t=K(e.url,`url`),i=pe(e.options),a=await this.options.httpFetch(t,i);this.sendResponse(n,!0,a);return}case`storage_get`:{this.assertCapability(`storage.readwrite`);let e=K(q(r,`storage_get params`).key,`key`),t=await this.options.storageGet(e);this.sendResponse(n,!0,t);return}case`storage_set`:{this.assertCapability(`storage.readwrite`);let e=q(r,`storage_set params`),t=K(e.key,`key`);await this.options.storageSet(t,e.value),this.sendResponse(n,!0,null);return}case`storage_delete`:{this.assertCapability(`storage.readwrite`);let e=K(q(r,`storage_delete params`).key,`key`);await this.options.storageDelete(e),this.sendResponse(n,!0,null);return}case`storage_keys`:{this.assertCapability(`storage.readwrite`);let e=await this.options.storageKeys();this.sendResponse(n,!0,e);return}case`clipboard_write_text`:{this.assertCapability(`clipboard.write`);let e=G(q(r,`clipboard_write_text params`).text);await this.options.clipboardWriteText(e),this.sendResponse(n,!0,null);return}case`agent_inject_context`:{this.assertCapability(`agent.context.write`);let e=K(q(r,`agent_inject_context params`).content,`content`);this.options.injectAgentContext(e),this.sendResponse(n,!0,null);return}case`agent_steer`:{this.assertCapability(`agent.steer`);let e=K(q(r,`agent_steer params`).content,`content`);this.options.steerAgent(e),this.sendResponse(n,!0,null);return}case`agent_follow_up`:{this.assertCapability(`agent.followup`);let e=K(q(r,`agent_follow_up params`).content,`content`);this.options.followUpAgent(e),this.sendResponse(n,!0,null);return}case`skills_list`:{this.assertCapability(`skills.read`);let e=await this.options.listSkills();this.sendResponse(n,!0,e);return}case`skills_read`:{this.assertCapability(`skills.read`);let e=K(q(r,`skills_read params`).name,`name`),t=await this.options.readSkill(e);this.sendResponse(n,!0,t);return}case`skills_install`:{this.assertCapability(`skills.write`);let e=q(r,`skills_install params`),t=K(e.name,`name`),i=K(e.markdown,`markdown`);await this.options.installSkill(t,i),this.sendResponse(n,!0,null);return}case`skills_uninstall`:{this.assertCapability(`skills.write`);let e=K(q(r,`skills_uninstall params`).name,`name`);await this.options.uninstallSkill(e),this.sendResponse(n,!0,null);return}case`download_file`:{this.assertCapability(`download.file`);let e=q(r,`download_file params`),t=K(e.filename,`filename`);if(typeof e.content!=`string`)throw Error(`download_file content must be a string.`);let i=e.content,a=typeof e.mimeType==`string`?e.mimeType:void 0;this.options.downloadFile(t,i,a),this.sendResponse(n,!0,null);return}case`connections_register`:{this.assertCapability(`connections.readwrite`);let e=be(q(r,`connections_register params`).definition),t=this.options.registerConnection(e);this.sendResponse(n,!0,{connectionId:t});return}case`connections_unregister`:{this.assertCapability(`connections.readwrite`);let e=K(q(r,`connections_unregister params`).connectionId,`connectionId`);this.options.unregisterConnection(e),this.sendResponse(n,!0,null);return}case`connections_list`:{this.assertCapability(`connections.readwrite`);let e=await this.options.listConnections();this.sendResponse(n,!0,e);return}case`connections_get`:{this.assertCapability(`connections.readwrite`);let e=K(q(r,`connections_get params`).connectionId,`connectionId`),t=await this.options.getConnection(e);this.sendResponse(n,!0,t);return}case`connections_get_secrets`:{this.assertCapability(`connections.secrets.read`);let e=K(q(r,`connections_get_secrets params`).connectionId,`connectionId`),t=await this.options.getConnectionSecrets(e);this.sendResponse(n,!0,t);return}case`connections_set_secrets`:{this.assertCapability(`connections.readwrite`);let e=q(r,`connections_set_secrets params`),t=K(e.connectionId,`connectionId`),i=ve(e.secrets);await this.options.setConnectionSecrets(t,i),this.sendResponse(n,!0,null);return}case`connections_clear_secrets`:{this.assertCapability(`connections.readwrite`);let e=K(q(r,`connections_clear_secrets params`).connectionId,`connectionId`);await this.options.clearConnectionSecrets(e),this.sendResponse(n,!0,null);return}case`connections_mark_validated`:{this.assertCapability(`connections.readwrite`);let e=K(q(r,`connections_mark_validated params`).connectionId,`connectionId`);await this.options.markConnectionValidated(e),this.sendResponse(n,!0,null);return}case`connections_mark_invalid`:{this.assertCapability(`connections.readwrite`);let e=q(r,`connections_mark_invalid params`),t=K(e.connectionId,`connectionId`),i=K(e.reason,`reason`);await this.options.markConnectionInvalid(t,i),this.sendResponse(n,!0,null);return}case`connections_mark_status`:{this.assertCapability(`connections.readwrite`);let e=q(r,`connections_mark_status params`),t=K(e.connectionId,`connectionId`),i=Q(e.status),a=typeof e.reason==`string`&&e.reason.trim().length>0?e.reason:void 0;await this.options.markConnectionStatus(t,i,a),this.sendResponse(n,!0,null);return}case`toast`:{this.assertCapability(`ui.toast`);let e=G(q(r,`toast params`).message);this.options.toast(e),this.sendResponse(n,!0,null);return}case`overlay_show`:{this.assertCapability(`ui.overlay`);let e=q(r,`overlay_show params`),t=L(a(e.tree),e=>{this.overlayActionIds.has(e)&&this.dispatchSandboxUiAction(e)});this.replaceActionIds(this.overlayActionIds,t),this.sendResponse(n,!0,null);return}case`overlay_show_text`:{this.assertCapability(`ui.overlay`);let e=L(I(G(q(r,`overlay_show_text params`).text)),()=>{});this.replaceActionIds(this.overlayActionIds,e),this.sendResponse(n,!0,null);return}case`overlay_dismiss`:this.assertCapability(`ui.overlay`),this.overlayActionIds.clear(),R(),this.sendResponse(n,!0,null);return;case`widget_show`:{this.assertCapability(`ui.widget`);let e=q(r,`widget_show params`),t=a(e.tree);if(this.widgetApiV2Enabled){let e=H({ownerId:this.widgetOwnerId,widgetId:Z,node:t,onAction:e=>{let t=this.widgetActionIdsByWidgetId.get(Z);!t||!t.has(e)||this.dispatchSandboxUiAction(e)},placement:`above-input`,order:0});this.replaceWidgetActionIds(Z,e)}else{let e=B(t,e=>{let t=this.widgetActionIdsByWidgetId.get(Z);!t||!t.has(e)||this.dispatchSandboxUiAction(e)});this.replaceWidgetActionIds(Z,e)}this.sendResponse(n,!0,null);return}case`widget_show_text`:{this.assertCapability(`ui.widget`);let e=I(G(q(r,`widget_show_text params`).text));if(this.widgetApiV2Enabled){let t=H({ownerId:this.widgetOwnerId,widgetId:Z,node:e,onAction:()=>{},placement:`above-input`,order:0});this.replaceWidgetActionIds(Z,t)}else{let t=B(e,()=>{});this.replaceWidgetActionIds(Z,t)}this.sendResponse(n,!0,null);return}case`widget_dismiss`:this.assertCapability(`ui.widget`),this.clearWidgetActionIds(Z),this.widgetApiV2Enabled?T(this.widgetOwnerId,Z):V(),this.sendResponse(n,!0,null);return;case`widget_upsert`:{if(this.assertCapability(`ui.widget`),!this.widgetApiV2Enabled)throw Error(`Widget API v2 is disabled. Enable /experimental on extension-widget-v2.`);let e=q(r,`widget_upsert params`),t=K(e.widgetId,`widgetId`),i=a(e.tree),o=typeof e.title==`string`?e.title:void 0,s=ue(e.placement),c=le(e.order),l=J(e.minHeightPx),u=J(e.maxHeightPx),d=Y(e.collapsible),f=Y(e.collapsed),p=H({ownerId:this.widgetOwnerId,widgetId:t,node:i,onAction:e=>{let n=this.widgetActionIdsByWidgetId.get(t);!n||!n.has(e)||this.dispatchSandboxUiAction(e)},...o===void 0?{}:{title:o},...s===void 0?{}:{placement:s},...c===null?{}:{order:c},...d===void 0?{}:{collapsible:d},...f===void 0?{}:{collapsed:f},...l===void 0?{}:{minHeightPx:l},...u===void 0?{}:{maxHeightPx:u}});this.replaceWidgetActionIds(t,p),this.sendResponse(n,!0,null);return}case`widget_remove`:{if(this.assertCapability(`ui.widget`),!this.widgetApiV2Enabled)throw Error(`Widget API v2 is disabled. Enable /experimental on extension-widget-v2.`);let e=K(q(r,`widget_remove params`).widgetId,`widgetId`);this.clearWidgetActionIds(e),T(this.widgetOwnerId,e),this.sendResponse(n,!0,null);return}case`widget_clear`:if(this.assertCapability(`ui.widget`),!this.widgetApiV2Enabled)throw Error(`Widget API v2 is disabled. Enable /experimental on extension-widget-v2.`);this.clearAllWidgetActionIds(),E(this.widgetOwnerId),this.sendResponse(n,!0,null);return;case`subscribe_agent_events`:{this.assertCapability(`agent.events.read`);let e=K(q(r,`subscribe_agent_events params`).subscriptionId,`subscriptionId`);if(!this.eventSubscriptions.has(e)){let t=this.options.subscribeAgentEvents(t=>{this.sendEvent(`agent_event`,{subscriptionId:e,event:t})});this.eventSubscriptions.set(e,t)}this.sendResponse(n,!0,null);return}case`unsubscribe_agent_events`:{let e=K(q(r,`unsubscribe_agent_events params`).subscriptionId,`subscriptionId`),t=this.eventSubscriptions.get(e);t&&(this.eventSubscriptions.delete(e),t()),this.sendResponse(n,!0,null);return}default:throw Error(`Unsupported sandbox request method: ${t}`)}}catch(e){this.sendResponse(n,!1,W(e))}}};async function $(e){if(typeof document>`u`||typeof window>`u`)throw Error(`Sandbox runtime is only available in a browser environment.`);let t=new Se(e);try{await t.waitUntilReady()}catch(e){throw await t.dispose(!1),e}let n=!1;return{deactivate:async()=>{n||(n=!0,await t.dispose(!0))}}}export{w as a,T as i,ge as n,E as r,$ as t};