
const API_URL = "http://127.0.0.1:8000";

async function apiRequest(url, token) {
  const response = await fetch(`${API_URL}${url}`, {
    method: "GET",
    headers: {
      Accept: "application/json",
      Authorization: `Bearer ${token}`,
    },
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.detail || "Impossible de récupérer les données.");
  }

  return data;
}

export function getConversations(token) {
  return apiRequest("/api/conversations", token);
}

export function getConversationMessages(id, token) {
  return apiRequest(`/api/conversations/${id}/messages`, token);
}
