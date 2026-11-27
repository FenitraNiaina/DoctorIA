
import { useEffect, useState } from "react";
import { getConversations } from "../services/conversations";

function Sidebar({
  token,
  selectedConversationId,
  onSelectConversation,
  onNewConversation,
  refreshKey,
}) {
  const [conversations, setConversations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!token) return;

    let cancelled = false;

    async function loadConversations() {
      setLoading(true);
      setError("");

      try {
        const data = await getConversations(token);

        if (!cancelled) {
          setConversations(data.conversations || []);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err.message);
        }
      } finally {
        if (!cancelled) setLoading(false);
      }
    }

    loadConversations();

    return () => {
      cancelled = true;
    };
  }, [token, refreshKey]);

  return (
    <aside className="flex h-full w-72 shrink-0 flex-col border-r border-slate-200 bg-slate-50">
      <div className="p-4">
        <button
          onClick={onNewConversation}
          className="flex w-full items-center justify-center gap-2 rounded-xl bg-indigo-600 px-4 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
        >
          <span className="text-lg">+</span>
          Nouvelle conversation
        </button>
      </div>

      <div className="flex-1 overflow-y-auto px-3 pb-4">
        <p className="mb-3 px-2 text-xs font-semibold uppercase tracking-wider text-slate-400">
          Historique
        </p>

        {loading && (
          <p className="px-2 py-3 text-sm text-slate-400">
            Chargement...
          </p>
        )}

        {error && (
          <p className="px-2 py-3 text-sm text-red-500">
            {error}
          </p>
        )}

        {!loading && !error && conversations.length === 0 && (
          <p className="px-2 py-3 text-sm text-slate-400">
            Aucune conversation pour le moment.
          </p>
        )}

        <div className="space-y-1">
          {conversations.map((conversation) => (
            <button
              key={conversation.id}
              onClick={() => onSelectConversation(conversation.id)}
              className={`w-full truncate rounded-lg px-3 py-3 text-left text-sm transition ${
                selectedConversationId === conversation.id
                  ? "bg-indigo-100 font-semibold text-indigo-700"
                  : "text-slate-600 hover:bg-slate-200"
              }`}
              title={conversation.title || "Nouvelle conversation"}
            >
              <span className="mr-2">💬</span>
              {conversation.title || "Nouvelle conversation"}
            </button>
          ))}
        </div>
      </div>

      <div className="border-t border-slate-200 p-4">
        <p className="text-xs text-slate-400">
          DoctorAI · Assistant médical
        </p>
      </div>
    </aside>
  );
}

export default Sidebar;
