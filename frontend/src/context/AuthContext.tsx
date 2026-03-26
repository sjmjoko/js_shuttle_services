import { createContext, useContext, useEffect, useState, type ReactNode } from 'react';
import { authService } from '../services/authService';
import type { AuthUser } from '../types';

interface AuthContextType {
  user: AuthUser | null;
  loading: boolean;
  signIn: (email: string, password: string) => Promise<void>;
  signUp: (email: string, password: string, name: string) => Promise<void>;
  confirmSignUp: (email: string, code: string) => Promise<void>;
  signOut: () => void;
  isAdmin: boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    authService.getCurrentUser().then((u) => {
      setUser(u);
      if (u) localStorage.setItem('ndeya_token', u.token);
      setLoading(false);
    });
  }, []);

  const signIn = async (email: string, password: string) => {
    const u = await authService.signIn(email, password);
    setUser(u);
  };

  const signUp = async (email: string, password: string, name: string) => {
    await authService.signUp(email, password, name);
  };

  const confirmSignUp = async (email: string, code: string) => {
    await authService.confirmSignUp(email, code);
  };

  const signOut = () => {
    authService.signOut();
    setUser(null);
  };

  const isAdmin = user?.groups?.includes('admin') ?? false;

  return (
    <AuthContext.Provider value={{ user, loading, signIn, signUp, confirmSignUp, signOut, isAdmin }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used within AuthProvider');
  return ctx;
}
