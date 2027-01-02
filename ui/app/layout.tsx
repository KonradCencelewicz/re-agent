import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: {
    default: "RE-Agent",
    template: "%s | RE-Agent",
  },
  description: "Research new features for your apps and manage the results.",
  icons: {
    icon: "/logo/favicon.svg",
  },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="en"
      className={"h-full antialiased"}
    >
      <body className={"min-h-full flex flex-col"}>{children}</body>
    </html>
  );
}
