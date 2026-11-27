
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import "katex/dist/katex.min.css";

function Message({ message }) {
  const isUser = message.role === "user";
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(message.content);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch (error) {
      console.error("Impossible de copier :", error);
    }
  };

  return (
    <div className={`flex w-full ${isUser ? "justify-end" : "justify-start"}`}>
      <div className={`flex max-w-[95%]  flex-col gap-2 sm:max-w-[90%] ${isUser ? "items-end" : "items-start"}`}>

        {/* IDENTITÉ DE L'ASSISTANT */}
        {!isUser && (
          <div className="flex items-center gap-2 px-1 ">
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-indigo-100 text-indigo-600">
              <span className="text-lg">🩺</span>
            </div>
            <div>
              <p className="text-sm font-bold text-slate-800">DoctorAI</p>
              <p className="text-[11px] text-slate-400">Assistant médical</p>
            </div>
          </div>
        )}

        {/* CONTENU DU MESSAGE */}
        <div
          className={`min-w-0  bg-indigo-500 overflow-hidden rounded-2xl px-4 py-3 sm:px-5 sm:py-0 ${
            isUser
              ? "rounded-br-smbg-linear-to-br from-indigo-600 to-violet-600 text-white shadow-md shadow-indigo-100"
              : "w-full rounded-tl-sm border border-slate-100 bg-white text-slate-700 shadow-sm"
          }`}
        >
          <div className={`message-content ${isUser ? "user-content" : ""}`}>
            <ReactMarkdown
              remarkPlugins={[remarkGfm, remarkMath]}
              rehypePlugins={[rehypeKatex]}
              components={{
                a: ({ ...props }) => (
                  <a
                    {...props}
                    target="_blank"
                    rel="noopener noreferrer"
                    className={isUser
                      ? "font-medium text-indigo-100 underline underline-offset-2"
                      : "font-medium text-indigo-600 underline underline-offset-2 hover:text-indigo-800"
                    }
                  />
                ),

                table: ({ ...props }) => (
                  <div className="my-5 overflow-x-auto rounded-xl border border-slate-200">
                    <table {...props} className="w-full border-collapse text-left text-sm" />
                  </div>
                ),

                th: ({ ...props }) => (
                  <th {...props} className="border-b border-slate-200 bg-slate-50 px-4 py-3 font-semibold text-slate-700" />
                ),

                td: ({ ...props }) => (
                  <td {...props} className="border-b border-slate-100 px-4 py-3 text-slate-600" />
                ),

                blockquote: ({ ...props }) => (
                  <blockquote
                    {...props}
                    className="my-4 rounded-r-lg border-l-4 border-indigo-400 bg-indigo-50 px-4 py-3 text-slate-600"
                  />
                ),

                pre: ({ ...props }) => (
                  <pre
                    {...props}
                    className="my-4 overflow-x-auto rounded-xl bg-slate-900 p-4 text-sm leading-6 text-slate-100"
                  />
                ),

                code: ({ className, children, ...props }) => {
                  const isBlock = Boolean(className);

                  return (
                    <code
                      {...props}
                      className={
                        isBlock
                          ? "font-mono text-sm text-indigo-200"
                          : "rounded-md bg-slate-100 px-1.5 py-0.5 font-mono text-[0.9em] text-indigo-700"
                      }
                    >
                      {children}
                    </code>
                  );
                },

                hr: () => <hr className="my-6 border-slate-200" />,
              }}
            >
              {message.content}
            </ReactMarkdown>
          </div>
        </div>

        {/* ACTIONS DE LA RÉPONSE */}
        {!isUser && (
          <div className="flex items-center gap-3 px-1">
            <button
              type="button"
              onClick={handleCopy}
              className="flex items-center gap-1.5 rounded-lg px-2 py-1.5 text-xs font-medium text-slate-400 transition hover:bg-slate-100 hover:text-indigo-600"
              title="Copier la réponse"
            >
              {copied ? "✓ Copié" : "▢ Copier"}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}

export default Message;
