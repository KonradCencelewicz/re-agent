import Image from "next/image";

export default function Home() {
  return (<div>
    <Image src="logo/app-icon.svg" loading={"eager"} alt="RE-Agent" width={20} height={20} />
    Start...
  </div>);
}
