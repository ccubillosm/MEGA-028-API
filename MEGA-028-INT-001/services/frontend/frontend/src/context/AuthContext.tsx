import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from 'react';
import {
  configureAuthHandlers,
  getCurrentUser,
  postLogin,
} from '../services/api';
import type { LoginRequest, TokenResponse, UserResponse } from '../types/contracts';

export const AUTH_STORAGE_KEY = 'portal_auth_session';

interface StoredSession {
  accessToken: string;
  refreshToken: string;
  expiresAt: number; // epoch ms
}

export type LogoutReason = 'manual' | 'expired';

export interface AuthContextValue {
  user: UserResponse | null;
  accessToken: string | null;
  isAuthenticated: boolean;
  isInitializing: boolean;
  sessionNotice: string | null;
  clearSessionNotice: () => void;
  login: (credentials: LoginRequest) => Promise<UserResponse>;
  logout: (reason?: LogoutReason) => void;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

function readStoredSession(): StoredSession | null {
  try {
    const raw = window.sessionStorage.getItem(AUTH_STORAGE_KEY);
    if (!raw) {
      return null;
    }
    const parsed = JSON.parse(raw) as Partial<StoredSession>;
    if (
      typeof parsed.accessToken !== 'string' ||
      typeof parsed.refreshToken !== 'string' ||
      typeof parsed.expiresAt !== 'number'
    ) {
      return null;
    }
    return {
      accessToken: parsed.accessToken,
      refreshToken: parsed.refreshToken,
      expiresAt: parsed.expiresAt,
    };
  } catch {
    return null;
  }
}

function writeStoredSession(session: StoredSession | null): void {
  try {
    if (!session) {
      window.sessionStorage.removeItem(AUTH_STORAGE_KEY);
    } else {
      window.sessionStorage.setItem(AUTH_STORAGE_KEY, JSON.stringify(session));
    }
  } catch {
    // Ignore storage quota or privacy-mode errors gracefully
  }
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [session, setSession] = useState<StoredSession | null>(() => readStoredSession());
  const [user, setUser] = useState<UserResponse | null>(null);
  const [isInitializing, setIsInitializing] = useState<boolean>(true);
  const [sessionNotice, setSessionNotice] = useState<string | null>(null);

  const sessionRef = useRef<StoredSession | null>(session);
  sessionRef.current = session;

  const persistTokens = useCallback((tokens: TokenResponse): StoredSession => {
    const next: StoredSession = {
      accessToken: tokens.access_token,
      refreshToken: tokens.refresh_token,
      expiresAt: Date.now() + tokens.expires_in * 1000,
    };
    sessionRef.current = next;
    setSession(next);
    writeStoredSession(next);
    return next;
  }, []);

  const logout = useCallback((reason: LogoutReason = 'manual') => {
    sessionRef.current = null;
    setSession(null);
    setUser(null);
    writeStoredSession(null);
    if (reason === 'expired') {
      setSessionNotice('Tu sesión ha expirado. Inicia sesión nuevamente para continuar.');
    } else {
      setSessionNotice(null);
    }
  }, []);

  const clearSessionNotice = useCallback(() => {
    setSessionNotice(null);
  }, []);

  useEffect(() => {
    configureAuthHandlers({
      getAccessToken: () => sessionRef.current?.accessToken ?? null,
      getRefreshToken: () => sessionRef.current?.refreshToken ?? null,
      onTokensRefreshed: (tokens) => {
        persistTokens(tokens);
      },
      onUnauthorized: () => {
        logout('expired');
      },
    });
  }, [logout, persistTokens]);

  useEffect(() => {
    let active = true;

    async function hydrateSession() {
      const stored = readStoredSession();
      if (!stored) {
        if (active) {
          setIsInitializing(false);
        }
        return;
      }

      if (stored.expiresAt <= Date.now()) {
        if (active) {
          logout('expired');
          setIsInitializing(false);
        }
        return;
      }

      sessionRef.current = stored;
      setSession(stored);

      try {
        const profile = await getCurrentUser();
        if (active) {
          setUser(profile);
        }
      } catch {
        if (active) {
          logout('expired');
        }
      } finally {
        if (active) {
          setIsInitializing(false);
        }
      }
    }

    void hydrateSession();

    return () => {
      active = false;
    };
  }, [logout]);

  const login = useCallback(
    async (credentials: LoginRequest): Promise<UserResponse> => {
      const tokens = await postLogin(credentials);
      persistTokens(tokens);
      try {
        const profile = await getCurrentUser();
        setUser(profile);
        setSessionNotice(null);
        return profile;
      } catch (err) {
        logout('manual');
        throw err;
      }
    },
    [logout, persistTokens],
  );

  const isAuthenticated = Boolean(
    session && session.accessToken && session.expiresAt > Date.now() && user,
  );

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      accessToken: session?.accessToken ?? null,
      isAuthenticated,
      isInitializing,
      sessionNotice,
      clearSessionNotice,
      login,
      logout,
    }),
    [user, session?.accessToken, isAuthenticated, isInitializing, sessionNotice, clearSessionNotice, login, logout],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth debe utilizarse dentro de un AuthProvider');
  }
  return ctx;
}
