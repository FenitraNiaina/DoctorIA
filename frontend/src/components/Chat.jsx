
import { useEffect, useRef, useState } from "react";
import Message from "./Message";
import InputChat from "./InputChat";
import { sendMessage } from "../services/ai";
import { getConversationMessages } from "../services/conversations";
import { useAuth } from "../context/AuthContext";

function Chat({
  onLoginRequired,
  conversationId,
  onConversationCreated,
}) {
  const { token, isAuthenticated } = useAuth();

  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [loadingHistory, setLoadingHistory] = useState(false);

  const bottomRef = useRef(null);

  // Charger une ancienne conversation ou démarrer une nouvelle
  useEffect(() => {
    let cancelled = false;

    async function loadMessages() {
      if (!conversationId) {
        setMessages([]);
        return;
      }

      if (!token) return;

      setLoadingHistory(true);

      try {
        const data = await getConversationMessages(conversationId, token);

        if (!cancelled) {
          setMessages(data.messages || []);
        }
      } catch (error) {
        console.error("Erreur chargement historique :", error);

        if (!cancelled) {
          setMessages([]);
        }
      } finally {
        if (!cancelled) {
          setLoadingHistory(false);
        }
      }
    }

    loadMessages();

    return () => {
      cancelled = true;
    };
  }, [conversationId, token]);

  // Défilement automatique vers le dernier message
  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading, loadingHistory]);

  const handleSend = async (content) => {
    if (!isAuthenticated || !token) {
      onLoginRequired?.();
      return;
    }

    const userMessage = {
      id: `temp-user-${Date.now()}`,
      role: "user",
      content,
    };

    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);

    try {
      const data = await sendMessage(content, token, conversationId);

      setMessages((prev) => [
        ...prev,
        {
          id: `temp-assistant-${Date.now()}`,
          role: "assistant",
          content: data.reply,
        },
      ]);

      // Signaler à App qu'une nouvelle conversation a été créée
      if (!conversationId && data.conversation_id) {
        onConversationCreated?.(data.conversation_id);
      }
    } catch (error) {
      console.error("Erreur DoctorAI :", error);

      setMessages((prev) => [
        ...prev,
        {
          id: `error-${Date.now()}`,
          role: "assistant",
          content: `Désolé, une erreur est survenue : ${error.message}`,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="flex min-h-0 min-w-0 flex-1 flex-col px-4 py-5 sm:px-6">
      <div className="mx-auto flex w-full max-w-4xl flex-1 flex-col gap-6 overflow-y-auto py-5">

        {loadingHistory ? (
          <div className="flex flex-1 items-center justify-center">
            <p className="text-sm text-slate-400">
              Chargement de la conversation...
            </p>
          </div>
        ) : messages.length === 0 ? (
          <div className="flex flex-1 flex-col items-center justify-center text-center">
            <div className="mb-5 flex h-16 w-16 items-center justify-center rounded-2xl bg-indigo-100 text-3xl">
              🩺
            </div>

            <h1 className="text-3xl font-bold text-slate-800">
              Bonjour !
            </h1>

            <p className="mt-3 text-slate-500">
              Je suis DocteurAI. Comment puis-je vous aider aujourd'hui ?
            </p>
          </div>
        ) : (
          messages.map((message) => (
            <Message key={message.id} message={message} />
          ))
        )}

        {loading && (
          <div className="flex items-center gap-2 self-start rounded-2xl bg-slate-100 px-5 py-4">
            <span className="h-2 w-2 animate-bounce rounded-full bg-indigo-500" />
            <span className="h-2 w-2 animate-bounce rounded-full bg-indigo-500 [animation-delay:150ms]" />
            <span className="h-2 w-2 animate-bounce rounded-full bg-indigo-500 [animation-delay:300ms]" />
          </div>
        )}

        <div ref={bottomRef} />
      </div>

      <div className="mx-auto w-full max-w-4xl">
        <InputChat onSend={handleSend} disabled={loading || loadingHistory} />

        <p className="mt-3 text-center text-xs text-slate-400">
          DocteurAI peut commettre des erreurs. Vérifiez les informations
          médicales importantes auprès d'un professionnel.
        </p>
      </div>
    </main>
  );
}

export default Chat;
