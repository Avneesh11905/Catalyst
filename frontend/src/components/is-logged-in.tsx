import { useAuth } from "@/contexts/auth-context"
import { useEffect, useState } from "react"
import { Navigate, Outlet, useLocation } from "react-router-dom"

export const IsLoggedIn = () => {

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
        {isLoading? <></>  :<Outlet/>}
    </>
  )
}

export  const NotRequireAuth = () => {
    const { auth } = useAuth();
    const location = useLocation();

    return auth?.access_token
        ? <Navigate to='/' state={{ from: location }} replace />
        : <Outlet />
};



