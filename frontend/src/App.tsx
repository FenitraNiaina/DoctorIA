
import { useState } from "react";
import Chat from "./components/Chat";
import Sidebar from "./components/Sidebar";
import Login from "./pages/Login";
import Register from "./pages/Register";
import { AuthProvider, useAuth } from "./context/AuthContext";

function AppContent() {
  const [page, setPage] = useState<"chat" | "login" | "register">("chat");

  const [conversationId, setConversationId] = useState<string | null>(null);
  const [refreshHistory, setRefreshHistory] = useState(0);
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [chatKey, setChatKey] = useState(0);

  const { user, logout, loading, isAuthenticated, token } = useAuth();

  if (loading) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-slate-50">
        <div className="flex flex-col items-center gap-3">
          <div className="h-10 w-10 animate-spin rounded-full border-4 border-indigo-100 border-t-indigo-600" />
          <p className="text-sm font-medium text-slate-500">
            Chargement de DoctorAI...
          </p>
        </div>
      </div>
    );
  }

  const newConversation = () => {
    setConversationId(null);
    setChatKey((prev) => prev + 1);
    setPage("chat");
  };

  const selectConversation = (id: string) => {
    setConversationId(id);
    setPage("chat");
  };

  const handleConversationCreated = (id: string) => {
    setConversationId(id);
    setRefreshHistory((prev) => prev + 1);
  };

  const handleLogout = () => {
    logout();
    setConversationId(null);
    setChatKey((prev) => prev + 1);
    setPage("chat");
  };

  return (
    <div className="flex min-h-screen flex-col bg-white">
      {/* HEADER */}
      <header className="z-10 flex h-16 shrink-0 items-center justify-between border-b border-slate-200 bg-white px-4 sm:px-6">

        <div className="flex items-center gap-3">
          {isAuthenticated && page === "chat" && (
            <button
              onClick={() => setSidebarOpen((prev) => !prev)}
              className="rounded-lg p-2 text-slate-600 transition hover:bg-slate-100"
              title="Afficher ou masquer l'historique"
            >
              ☰
            </button>
          )}

          <button
            onClick={newConversation}
            className="text-2xl font-bold tracking-tight text-slate-900"
          >
            Doctor<span className="text-indigo-600">AI</span>
          </button>
        </div>

        {/* ACTIONS */}
        <div className="flex items-center gap-3">
          {isAuthenticated ? (
            <>
              <span className="hidden max-w-40 truncate text-sm text-slate-600 sm:block">
                {user?.full_name || user?.email}
              </span>

              <button
                onClick={handleLogout}
                className="rounded-lg border border-slate-200 px-4 py-2 text-sm font-semibold text-slate-600 transition hover:bg-slate-50"
              >
                Déconnexion
              </button>
            </>
          ) : (
            <>
              <button
                onClick={() => setPage("login")}
                className="rounded-lg px-3 py-2 text-sm font-semibold text-slate-600 transition hover:bg-slate-100"
              >
                Connexion
              </button>

              <button
                onClick={() => setPage("register")}
                className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white shadow-sm transition hover:bg-indigo-700"
              >
                Inscription
              </button>
            </>
          )}
        </div>
      </header>

      {/* MAIN CONTENT */}
      <main className="flex min-h-0 flex-1">
        {page === "chat" && (
          <>
            {isAuthenticated && token && sidebarOpen && (
              <Sidebar
                token={token}
                selectedConversationId={conversationId}
                onSelectConversation={selectConversation}
                onNewConversation={newConversation}
                refreshKey={refreshHistory}
              />
            )}

            <Chat
              key={chatKey}
              conversationId={conversationId}
              onConversationCreated={handleConversationCreated}
              onLoginRequired={() => setPage("login")}
            />
          </>
        )}

        {page === "login" && (
          <div className="flex flex-1 justify-center">
            <Login
              onRegister={() => setPage("register")}
              onSuccess={() => setPage("chat")}
            />
          </div>
        )}

        {page === "register" && (
          <div className="flex flex-1 justify-center">
            <Register
              onLogin={() => setPage("login")}
              onSuccess={() => setPage("chat")}
            />
          </div>
        )}
      </main>
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
