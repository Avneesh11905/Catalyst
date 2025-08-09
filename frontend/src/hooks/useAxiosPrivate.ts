import { useAuth } from "@/contexts/auth-context"
import { axiosPrivate } from "@/services/api"
import { useEffect } from "react"

const useAxiosPrivate = () => {
    const { RefreshAccessToken, auth } = useAuth()
    useEffect(() => {
        const requestIntercept = axiosPrivate.interceptors.request.use(
            config => {
                if (!config.headers['Authorization']) {
                    config.headers['Authorization'] = `Bearer ${auth?.access_token}`
                }
                return config;
            },(error) => Promise.reject(error)
        );
        const responseIntercept = axiosPrivate.interceptors.response.use(
            response => response,
            async error => {
                const prevRequest = error?.config;
                if (error?.response?.status === 403 && !prevRequest?.sent) {
                    prevRequest.sent = true
                    const newToken = await RefreshAccessToken()
                    prevRequest.headers['Authorization'] = `Bearer ${newToken}`
                    return axiosPrivate(prevRequest);
                }
                return Promise.reject(error)
            }   
        )
        return () => {
            axiosPrivate.interceptors.request.eject(requestIntercept)
            axiosPrivate.interceptors.response.eject(responseIntercept)

        }

    },[auth,RefreshAccessToken])
    return axiosPrivate;
}

export default useAxiosPrivate;