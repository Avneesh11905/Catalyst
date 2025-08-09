import { Form, FormControl,  FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form"
import { Input } from "@/components/ui/input"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { z } from "zod"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import api from "@/services/api"
import { useAuth } from "@/contexts/auth-context"
import {  useNavigate } from "react-router-dom"

const formSchema = z.object({
  username: z.string().min(2, {
    message: "Username must be at least 2 characters.",
  }),
  password: z.string().min(2, {
    message: "Password must be at least 2 characters.",
  }),
})
const Login = () => {
    const form_login = useForm<z.infer<typeof formSchema>>({
        resolver: zodResolver(formSchema),
        defaultValues: {
        username: "",
        password: "",
        },
    })
    const { setAuth } = useAuth()
    const navigate = useNavigate()
    const onSubmit = async  (values: z.infer<typeof formSchema>) => {
        try{
            const res = await api.post('/auth/login', values)
            setAuth(res.data)
            navigate('/')
        }catch(err: any){
            if (err.response){
                form_login.setError('username', {
                    message: err.response.data,
                })
                form_login.setError('password', {
                    message: err.response.data,
                })
                console.log(err.response.data)
                console.log(err.response.headers)
            }else{
                console.log(err.message)
            }
        }
    }

  return (
    <div className="flex flex-col items-center justify-center h-screen">    
        <Card className="w-full max-w-md">
            <CardHeader>
                <CardTitle>Login</CardTitle>
            </CardHeader>
            <CardContent>
                <Form {...form_login}>
                    <form onSubmit={form_login.handleSubmit(onSubmit)} className="space-y-6">
                        <FormField
                            control={form_login.control}
                            name="username"
                            render={({ field }) => (
                                <FormItem>
                                <FormLabel>Username</FormLabel>
                                <FormControl>
                                    <Input placeholder="Catalyst@ML" {...field} />
                                </FormControl>
                                <FormMessage />
                                </FormItem>
                            )}
                        />
                        <FormField 
                            control={form_login.control} 
                            name="password" 
                            render={({ field }) => (
                                <FormItem>
                                    <FormLabel>Password</FormLabel>
                                    <FormControl>
                                        <Input placeholder="Catalyst@ML" {...field} />
                                    </FormControl>
                                    <FormMessage />
                                </FormItem>
                            )}
                        />  
                        <div className="flex justify-end">
                            <Button variant='link' type="button" onClick={()=>navigate('/register')}>Register</Button>
                        </div>
                        

                        <Button className="w-full" type="submit">Submit</Button>
                    </form>
                </Form>
            </CardContent>
        </Card>
    </div>

  )
}

export default Login
