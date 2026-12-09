import type { Metadata, Viewport } from "next";
import { Inter } from "next/font/google";
import "@/styles/globals.css";
import { AppProvider } from "@/providers/app-provider";

const inter = Inter({
  subsets: ["latin"],
  variable: "--font-inter",
  display: "swap",
  weight: ["400", "500", "600", "700", "800"],
});

export const viewport: Viewport = {
  themeColor: "#ffffff",
  width: "device-width",
  initialScale: 1,
  maximumScale: 5,
};

export const metadata: Metadata = {
  title: {
    default: "Voluntra — AI-Powered Volunteer Management Platform",
    template: "%s | Voluntra",
  },
  description:
    "Empowering Communities Through Smart AI Volunteering. Connect volunteers, organizers, and institutions with AI skill matching, digital ID cards, and instant verified PDF certificates.",
  keywords: [
    "Volunteering Platform",
    "AI Volunteer Matching",
    "Community Drives",
    "Digital Volunteer ID",
    "Verified Certificates",
    "NGO Management",
    "Voluntra India",
  ],
  authors: [{ name: "Voluntra Team", url: "https://voluntra.org" }],
  creator: "Voluntra Platform Inc.",
  publisher: "Voluntra Platform Inc.",
  metadataBase: new URL(
    process.env.NEXT_PUBLIC_APP_URL || "https://voluntra.org"
  ),
  alternates: { canonical: "/" },
  manifest: "/manifest.json",
  icons: {
    icon: [
      { url: "/favicon.ico", sizes: "any" },
      { url: "/icons/icon-192x192.png", type: "image/png", sizes: "192x192" },
    ],
    apple: "/apple-icon.png",
  },
  openGraph: {
    type: "website",
    locale: "en_IN",
    url: "https://voluntra.org",
    title: "Voluntra — AI-Powered Volunteer Management Platform",
    description:
      "Empowering Communities Through Smart AI Volunteering. AI matching, digital ID cards, and verified certificates.",
    siteName: "Voluntra",
    images: [
      {
        url: "/og-image.jpg",
        width: 1200,
        height: 630,
        alt: "Voluntra — AI Volunteer Management Platform",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "Voluntra — Smart AI Volunteering Platform",
    description:
      "Empowering Communities Through Smart AI Volunteering. AI skill matching, digital IDs, and verified certificates.",
    creator: "@voluntra_app",
    images: ["/og-image.jpg"],
  },
  robots: {
    index: true,
    follow: true,
    googleBot: {
      index: true,
      follow: true,
      "max-video-preview": -1,
      "max-image-preview": "large",
      "max-snippet": -1,
    },
  },
};

const jsonLd = {
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  name: "Voluntra",
  applicationCategory: "BusinessApplication",
  description:
    "AI-Powered Volunteer Management Platform empowering communities through smart volunteering.",
  url: "https://voluntra.org",
  operatingSystem: "Web",
  offers: {
    "@type": "Offer",
    price: "0",
    priceCurrency: "INR",
  },
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" suppressHydrationWarning className={inter.variable}>
      <head>
        <script
          type="application/ld+json"
          dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }}
        />
      </head>
      <body className="min-h-screen bg-background font-sans antialiased text-foreground">
        <AppProvider>{children}</AppProvider>
      </body>
    </html>
  );
}
