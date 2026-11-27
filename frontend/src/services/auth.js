const API_URL = "http://127.0.0.1:8000"

//inscription
export async function registerUser(userData) {
    const response = await fetch(`${API_URL}/api/auth/register`, {
        method: "POST",
        headers: {
            "Content-type":"application/json",
            Accept: "application/json",
        },
        body: JSON.stringify(userData),
    });

    const data = await response.json();

    if(!response.ok) {
        throw new Error(
            typeof data.detail === "string"
            ? data.detail
            : "Impossible de créer le compte."
        );
    }

    return data;
}

export async function loginUser(credentials) {
    const response = await fetch(`${API_URL}/api/auth/login`, {
        method: "POST",
        headers: {
            "Content-type":"application/json",
            Accept: "application/json",
        },
        body: JSON.stringify(credentials),
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(
            typeof data.detail === "string"
            ? data.detail 
            : "Email ou mot de passe incorrect."

        );
    }

    return data;
}

export async function getCurrentUser(token) {
    const response = await fetch(`${API_URL}/api/auth/me`, {
        headers: {
            Accept: "application/json",
            Authorization: `Bearer ${token}`,
        },
    });
    const data = await response.json();

    if (!response.ok) {
        throw new Error("Session expirée ou invalide.");
    }

    return data;
}