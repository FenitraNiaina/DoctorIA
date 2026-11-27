
import type { ComponentType } from "react";

interface ChatProps {
  onLoginRequired: () => void;
  conversationId: string | null;
  onConversationCreated: (id: string) => void;
}

declare const Chat: ComponentType<ChatProps>;

export default Chat;
