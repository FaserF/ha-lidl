import { css, html, nothing, type TemplateResult } from "lit";
import { renderEmptyState, renderStatusPill } from "./primitives";

export interface HaChatMessage {
  id: string;
  role: "user" | "assistant" | "system";
  author?: string;
  text: string;
  timestamp?: string;
  status?: "sending" | "sent" | "error" | "streaming";
  meta?: string;
}

export interface HaChatComposerOptions {
  value: string;
  placeholder?: string;
  disabled?: boolean;
  sending?: boolean;
  sendLabel?: string;
  onInput: (val: string) => void;
  onSend: () => void;
}

export const haChatStyles = css`
  .ha-chat-shell {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .ha-chat-feed {
    display: flex;
    flex-direction: column;
    gap: 10px;
    max-height: 52vh;
    overflow-y: auto;
    padding: 4px 2px;
  }
  .ha-chat-msg {
    max-width: min(86%, 620px);
    padding: 11px 14px;
    border-radius: 16px;
    border: 1px solid var(--ha-ui-glass-border);
    background: var(--ha-ui-glass-bg);
    backdrop-filter: var(--ha-ui-glass-blur);
    -webkit-backdrop-filter: var(--ha-ui-glass-blur);
    animation: ha-tab-enter 220ms var(--ha-ui-spring) both;
  }
  .ha-chat-msg.user {
    align-self: flex-end;
    background: color-mix(in srgb, var(--accent) 18%, var(--ha-ui-glass-elevated));
    border-color: color-mix(in srgb, var(--accent) 34%, var(--ha-ui-glass-border));
    border-bottom-right-radius: 5px;
  }
  .ha-chat-msg.assistant {
    align-self: flex-start;
    border-bottom-left-radius: 5px;
  }
  .ha-chat-msg.system {
    align-self: center;
    max-width: 100%;
    font-size: 0.8rem;
    color: var(--muted);
  }
  .ha-chat-meta {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-size: 0.72rem;
    color: var(--muted);
    margin-bottom: 4px;
  }
  .ha-chat-body {
    margin: 0;
    font-size: 0.88rem;
    line-height: 1.48;
    white-space: pre-wrap;
    word-break: break-word;
  }
  .ha-chat-composer {
    display: flex;
    gap: 8px;
    align-items: flex-end;
    padding: 8px;
    border-radius: 16px;
    background: var(--ha-ui-glass-elevated);
    border: 1px solid var(--ha-ui-glass-border);
    backdrop-filter: var(--ha-ui-glass-blur);
    -webkit-backdrop-filter: var(--ha-ui-glass-blur);
  }
  .ha-chat-input {
    flex: 1 1 auto;
    min-height: 40px;
    max-height: 140px;
    resize: vertical;
    border: none;
    background: transparent;
    color: var(--primary-text-color);
    font: inherit;
    font-size: 0.88rem;
    padding: 6px 8px;
    outline: none;
  }
`;

/** Render a glassmorphic chat/thread feed for agents, bots, or messaging integrations. */
export function renderChatThread(
  messages: ReadonlyArray<HaChatMessage>,
  emptyTitle = "No messages yet",
  emptySubtitle = "Send a message or prompt to start.",
): TemplateResult {
  if (!messages.length) {
    return renderEmptyState({ title: emptyTitle, subtitle: emptySubtitle });
  }
  return html`
    <div class="ha-chat-feed" role="log" aria-live="polite">
      ${messages.map(
        (m) => html`
          <div class="ha-chat-msg ${m.role}">
            <div class="ha-chat-meta">
              <span>${m.author ?? (m.role === "user" ? "You" : m.role === "assistant" ? "Agent" : "System")}</span>
              <span style="display:inline-flex;align-items:center;gap:6px">
                ${m.status && m.status !== "sent"
                  ? renderStatusPill(
                      m.status,
                      m.status === "error" ? "neg" : m.status === "streaming" ? "accent" : "warn",
                    )
                  : nothing}
                ${m.timestamp ? html`<span>${m.timestamp}</span>` : nothing}
              </span>
            </div>
            <p class="ha-chat-body">${m.text}</p>
            ${m.meta ? html`<div style="font-size:0.74rem;color:var(--muted);margin-top:4px">${m.meta}</div>` : nothing}
          </div>
        `,
      )}
    </div>
  `;
}

/** Render a pill-styled chat prompt composer with Enter-to-send support. */
export function renderChatComposer(opts: HaChatComposerOptions): TemplateResult {
  return html`
    <div class="ha-chat-composer">
      <textarea
        class="ha-chat-input"
        rows="1"
        .value=${opts.value}
        ?disabled=${Boolean(opts.disabled || opts.sending)}
        placeholder=${opts.placeholder ?? "Type a message..."}
        @input=${(e: Event) => opts.onInput((e.target as HTMLTextAreaElement).value)}
        @keydown=${(e: KeyboardEvent) => {
          if (e.key === "Enter" && !e.shiftKey) {
            e.preventDefault();
            if (opts.value.trim() && !opts.disabled && !opts.sending) opts.onSend();
          }
        }}
      ></textarea>
      <button
        class="ha-ui-btn primary"
        ?disabled=${Boolean(opts.disabled || opts.sending || !opts.value.trim())}
        @click=${opts.onSend}
      >
        ${opts.sending ? "..." : opts.sendLabel ?? "Send"}
      </button>
    </div>
  `;
}
