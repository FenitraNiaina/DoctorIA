
import type { ComponentType } from "react";

interface SidebarProps {
  token: string;
  selectedConversationId: string | null;
  onSelectConversation: (id: string) => void;
  onNewConversation: () => void;
  refreshKey: number;
}

declare const Sidebar: ComponentType<SidebarProps>;

export default Sidebar;
