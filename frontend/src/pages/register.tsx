import { Form, FormControl, FormDescription, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form"
import { Input } from "@/components/ui/input"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { z } from "zod"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import api from "@/services/api"
import { useNavigate } from "react-router-dom"

const formSchema = z.object({
    username: z.string().min(2, {
        message: "Username must be at least 2 characters.",
    }),
    password: z.string().min(2, {
        message: "Password must be at least 2 characters.",
    }),
    repassword: z.string().min(2, {
        message: "Password must be at least 2 characters.",
    }),
    email: z.email({
        message: "Invalid email address"
    }),
    firstname: z.string().min(2, {
        message: "Firstname must be at least 2 characters.",
    }),
    lastname: z.string().min(2, {
        message: "Lastname must be at least 2 characters.",
    }),
})
.refine((data) => data.password === data.repassword, {
    message: "Passwords don't match",
    path: ["repassword"], 
});


const Register = () => {
    const form_register = useForm<z.infer<typeof formSchema>>({
        resolver: zodResolver(formSchema),
        defaultValues: {
        username: "",
        password: "",
        repassword: "",
        email: "",
        firstname: "",
        lastname: "",
        },
    })
    const navigate = useNavigate()

    const onRegisterSubmit = async  (values: z.infer<typeof formSchema>) => {
        try{
            const vals = {
                username: values.username,
                password: values.password,
                full_name: values.firstname + " " + values.lastname,
                email: values.email,
            }
            const res = await api.post('/auth/register', vals)
            navigate('/otp')
            console.log(res.data)
        }catch(err: any){
            if (err.response?.data?.field){
                form_register.setError(err.response.data.field, {
                    message: err.response.data.message,
                })
            }else if (err.response){
                console.log(err.response)
            }else{
                console.log(err.message)
            }
        }
    }
  return (
    <div className="flex flex-col items-center justify-center h-screen">
        <Card className="w-full max-w-sm">
            <CardHeader>
                <CardTitle>Register</CardTitle>
            </CardHeader>
            <CardContent>
                <Form {...form_register}>
                    <form onSubmit={form_register.handleSubmit(onRegisterSubmit)} className="space-y-6   ">
                        <FormField 
                            control={form_register.control} 
                            name="email" 
                            render={({ field }) => (
                                <FormItem>
                                    <FormLabel>Email</FormLabel>
                                    <FormDescription>    
                                        This is your email.
                                    </FormDescription>
                                    <FormControl>
                                        <Input placeholder="Catalyst@ML" {...field} />
                                    </FormControl>
                                    <FormMessage />
                                </FormItem>
                            )}
                        />
                        <div className="grid grid-cols-2 gap-4">
                            <FormField 
                                control={form_register.control} 
                                name="firstname" 
                                render={({ field }) => (
                                    <FormItem>
                                        <FormLabel>First Name</FormLabel>
                                        <FormControl>
                                            <Input placeholder="Catalyst@ML" {...field} />
                                        </FormControl>
                                        <FormMessage />
                                    </FormItem>
                                )}
                            />
                            <FormField 
                                control={form_register.control} 
                                name="lastname" 
                                render={({ field }) => (
                                    <FormItem>
                                        <FormLabel>Last Name</FormLabel>
                                        <FormControl>
                                            <Input placeholder="Catalyst@ML" {...field} />
                                        </FormControl>
                                        <FormMessage />
                                    </FormItem>
                                )}
                            />
                        </div>
                        <FormField
                            control={form_register.control}
                            name="username"
                            render={({ field }) => (
                                <FormItem>
                                <FormLabel>Username</FormLabel>
                                <FormDescription>
                                    This is your public display name.
                                </FormDescription>
                                <FormControl>
                                    <Input placeholder="Catalyst@ML" {...field} />
                                </FormControl>
                                <FormMessage />
                                </FormItem>
                            )}
                        />
                        <FormField 
                            control={form_register.control} 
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
                        <FormField 
                            control={form_register.control} 
                            name="repassword" 
                            render={({ field }) => (
                                <FormItem>
                                    <FormLabel>Confirm Password</FormLabel>
                                    <FormControl>
                                        <Input placeholder="Catalyst@ML" {...field} />
                                    </FormControl>
                                    <FormMessage />
                                </FormItem>
                            )}
                        />

                        <Button type="submit">Submit</Button>
                    </form>
                </Form>
            </CardContent>
        </Card>
    </div>

  )
}

export default Register
