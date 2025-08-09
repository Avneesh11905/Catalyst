import { LogoutButton } from "@/components/logout-button"
import { Button } from "@/components/ui/button"
import useAxiosPrivate from "@/hooks/useAxiosPrivate"

const Home = () => {
  const axios_private = useAxiosPrivate()
  const onclick = async () => {
    try{
      const res = await axios_private.get('/test')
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
      <LogoutButton/>
      <Button onClick={()=>onclick()}>Hello</Button>
    </div>
  )
}
export default Home
