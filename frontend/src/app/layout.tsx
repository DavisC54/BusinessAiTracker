import "@/styles/globals.css";
import type { Metadata } from "next";
import Navbar from "@/components/Navbar";

export const metadata: Metadata = {
  title: "GameSensei — AI Gaming Coach",
  description:
    "Upload your gameplay clips and get AI-powered coaching feedback. Learn from the pros and level up your game.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-dark-900">
        <Navbar />
        <main>{children}</main>
      </body>
    </html>
  );
}
