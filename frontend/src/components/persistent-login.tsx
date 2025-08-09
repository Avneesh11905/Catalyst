import { useAuth } from "@/contexts/auth-context"
import { useEffect, useState } from "react"
import { Outlet , useLocation , Navigate } from "react-router-dom"

export const PersistentLogin = () => {

    const [isLoading, setIsLoading] = useState(true)
    const {auth ,RefreshAccessToken} = useAuth()

    useEffect(() => {
        const VerifyRefreshtoken = async () => {
            try{
                await RefreshAccessToken()
            }catch(err: any){
                console.error(err)
            }finally{
                setIsLoading(false)
            }
        }
        !auth?.access_token?.length!  ? VerifyRefreshtoken(): setIsLoading(false)
    },[])

  return (
    <>
        {isLoading? <></> : <Outlet/>}
    </>
  )
}

export const RequireAuth = () => {
    const { auth } = useAuth();
    const location = useLocation();

    return auth?.access_token
        ? <Outlet />
        : <Navigate to='/login' state={{ from: location }} replace />;
};


