
export interface User {
  id: string;
  full_name: string | null;
  email: string;
  role: string;
  is_active: boolean;
  email_verified: boolean;
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  user: User;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData {
  full_name: string;
  email: string;
  password: string;
}

export function loginUser(
  credentials: LoginCredentials
): Promise<AuthResponse>;

export function registerUser(
  userData: RegisterData
): Promise<AuthResponse>;

export function getCurrentUser(
  token: string
): Promise<{ user?: User } & Partial<User>>;
