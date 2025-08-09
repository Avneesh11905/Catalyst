import { createContext, useContext, useState, type ReactNode } from "react";
import api from "@/services/api";

type AuthObjectType = {
  access_token: string | null;
}
type AuthContextType = {
  auth: AuthObjectType|null;
  setAuth: React.Dispatch<React.SetStateAction<AuthObjectType>>
  RefreshAccessToken: () => Promise<string|null> 
};

type AuthProviderProps = {
  children: ReactNode;
};
const AuthContext = createContext<AuthContextType | null>(null);

const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
};


const AuthProvider = ({ children }: AuthProviderProps) => {
  const [auth, setAuth] = useState<AuthObjectType>({access_token: null});

  const RefreshAccessToken = async () => {
    const res = await  await api.get('/auth/refresh')
    if (res.status == 401){ 
      return null;
    }
    if (res.status == 200) {
      setAuth(prev => {
        return {...prev, access_token: res.data}
      });
      return res.data;
    }
  }

  return (
    <AuthContext.Provider value={{ auth , setAuth, RefreshAccessToken }}>
      {children}
    </AuthContext.Provider>
  );
};



export { AuthProvider, useAuth };