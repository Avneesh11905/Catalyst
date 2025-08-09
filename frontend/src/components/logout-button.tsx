import api from '@/services/api'
import { Button } from './ui/button'
import { LogOutIcon } from 'lucide-react'
import { useAuth } from '@/contexts/auth-context'

export const LogoutButton = () => {
    const { setAuth } = useAuth()
    const logout = async () => {
            const res = await api.get('/auth/logout')
            setAuth({access_token: null})
            console.log(res.data)
    }

    return (
        <Button variant="outline" size="icon" onClick={logout}>
            <LogOutIcon/>
        </Button>
    )
}

