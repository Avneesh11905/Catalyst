import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { InputOTP, InputOTPGroup, InputOTPSlot } from "@/components/ui/input-otp"
import { REGEXP_ONLY_DIGITS_AND_CHARS } from "input-otp"
import { z } from "zod"
import { useForm } from "react-hook-form"
import { zodResolver } from "@hookform/resolvers/zod"
import { Form, FormControl, FormDescription, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form"
import { Button } from "@/components/ui/button"
import api from "@/services/api"
import { useAuth } from "@/contexts/auth-context"
import { useNavigate } from "react-router-dom"


const OTPformSchema = z.object({
  otp : z.string().min(6, { 
    message: "OTP must be 6 digits",
  }),
})
const OtpPage = () => {
    const form_otp = useForm<z.infer<typeof OTPformSchema>>({
            resolver: zodResolver(OTPformSchema),
            defaultValues: {
            otp: '',
            },
        })
    const { setAuth } = useAuth()
    const navigate = useNavigate()
    const onOTPSubmit = async  (values: z.infer<typeof OTPformSchema>) => {
        try{
            const res =await api.post('/auth/verify-otp', values)
            setAuth(res.data)
            navigate('/')
        }catch(err: any){
            if (err.response){
                console.log(err.response.data)
                console.log(err.response.headers)
            }else{
                console.log(err.message)
            }
        }
        return 
    }
    const resend_otp = async () => {
        try{
            const res = await api.get('/auth/resend-otp')
            console.log(res.data)
        }catch(err: any){
            if (err.response){
                console.log(err.response.data)
                console.log(err.response.headers)
            }else{
                console.log(err.message)
            }
        }
    }
  return (
    <div className="flex flex-col items-center justify-center h-screen">
        <Card className="w-full max-w-sm">
            <CardHeader>
                <CardTitle>OTP</CardTitle>
            </CardHeader>
            <CardContent>
                <Form {...form_otp}>
                <form onSubmit={form_otp.handleSubmit(onOTPSubmit)} >
                    <FormField 
                            control={form_otp.control} 
                            name="otp" 
                            render={({ field }) => (
                                <FormItem >
                                    <FormLabel>Enter OTP sent on the entered email.</FormLabel>
                                    <FormDescription>    
                                    </FormDescription>
                                    <FormControl >
                                        <InputOTP maxLength={6} autoFocus pattern={REGEXP_ONLY_DIGITS_AND_CHARS} {...field} >
                                            <InputOTPGroup >
                                                <InputOTPSlot index={0}  />
                                                <InputOTPSlot index={1} />
                                            </InputOTPGroup>-
                                            <InputOTPGroup>
                                                <InputOTPSlot index={2} />
                                                <InputOTPSlot index={3} />
                                            </InputOTPGroup>-
                                            <InputOTPGroup>
                                                <InputOTPSlot index={4} />
                                                <InputOTPSlot index={5} />
                                            </InputOTPGroup>
                                        </InputOTP>
                                    </FormControl>
                                    <FormMessage />
                                </FormItem>
                            )}
                        />
                        <div className="flex justify-end">
                            <Button variant='link' type='button' onClick={resend_otp}>resend otp</Button>
                        </div>
                        <Button type="submit" className="w-full">Submit</Button>
                    
                </form>

                </Form>

            </CardContent>
        </Card>
    </div>
)
}

export default OtpPage
